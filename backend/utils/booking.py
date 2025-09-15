# backend/utils/booking.py
import json
import re
from dateutil import parser as dateparser
from backend.utils.cache import redis_client        # re-use your redis_client
from backend.utils.storage import save_appointment
from backend.utils.email_utils import send_email
import os

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")

APPOINTMENT_SLOTS = ["first_name", "last_name", "email", "phone", "date", "time"]
STATE_PREFIX = "booking:"  # keys will be booking:<user_id>

def _key(user_id: str):
    return f"{STATE_PREFIX}{user_id}"

def get_user_state(user_id: str):
    raw = redis_client.get(_key(user_id))
    return json.loads(raw) if raw else None

def set_user_state(user_id: str, state: dict):
    redis_client.set(_key(user_id), json.dumps(state))

def clear_user_state(user_id: str):
    redis_client.delete(_key(user_id))

def start_booking(user_id: str):
    state = {"intent": "book_appointment", "slots": {}, "progress": "first_name"}
    set_user_state(user_id, state)
    return state

def _validate_email(v: str):
    # simple regex validation
    if not v:
        return False
    email_re = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w+$")
    return bool(email_re.match(v))

def _validate_phone(v: str):
    # simple digits based validation (improve with phonenumbers lib)
    if not v:
        return False
    cleaned = re.sub(r"[^\d+]", "", v)
    return 7 <= len(re.sub(r"\D", "", cleaned)) <= 15

def _parse_date_time(v: str):
    # Try to extract date/time pairs. We will rely on dateutil for parsing.
    try:
        dt = dateparser.parse(v, fuzzy=True)
        return dt.date().isoformat(), dt.time().isoformat(timespec="minutes")
    except Exception:
        return None, None

def prompt_for(slot: str):
    prompts = {
        "first_name": "What's your first name?",
        "last_name": "What's your last name?",
        "email": "Please provide your email address.",
        "phone": "Please provide your phone number (include country code if possible).",
        "date": "Which date would you like? (e.g. 2025-09-16 or 'tomorrow')",
        "time": "What time would you like? (e.g. 14:30 or '3 pm')",
    }
    return prompts.get(slot, f"Please provide {slot}.")

async def finalize_booking(user_id: str, state: dict):
    # Save to DB
    slots = state["slots"]
    save_appointment(user_id, slots)

    # Prepare emails
    user_email = slots.get("email")
    full_name = f"{slots.get('first_name','')} {slots.get('last_name','')}"
    date = slots.get("date")
    time = slots.get("time")
    phone = slots.get("phone")

    subject_user = "Your appointment request is received"
    body_user = f"""
    <p>Hi {full_name},</p>
    <p>Your appointment is requested for <b>{date} at {time}</b>. We'll contact you at {phone} if needed.</p>
    <p>Thanks,<br/>College Team</p>
    """

    subject_admin = "New appointment booking"
    body_admin = f"""
    <p>New appointment booking:</p>
    <ul>
      <li>Name: {full_name}</li>
      <li>Email: {user_email}</li>
      <li>Phone: {phone}</li>
      <li>Date: {date}</li>
      <li>Time: {time}</li>
    </ul>
    """

    # Send emails (async)
    recipients_admin = [ADMIN_EMAIL] if ADMIN_EMAIL else []
    if user_email:
        await send_email([user_email], subject_user, body_user)
    if recipients_admin:
        await send_email(recipients_admin, subject_admin, body_admin)

def handle_user_message(user_id: str, message: str):
    """
    Main sync handler. Returns: (response_text: str, finished: bool)

    If this returns finished=True, the booking is complete and state is cleared.
    """
    # Normalize
    msg = message.strip()

    # Load state
    state = get_user_state(user_id)

    # Start flow if user explicitly asks to book
    if state is None:
        lower = msg.lower()
        if any(k in lower for k in ["book", "appointment", "reserve", "slot"]):
            state = start_booking(user_id)
            return prompt_for(state["progress"]), False
        else:
            # not in booking flow
            return None, False  # let the general RAG/chat handler respond

    # If user typed "cancel" anytime -> abort
    if "cancel" in msg.lower():
        clear_user_state(user_id)
        return "Your booking flow has been cancelled. If you want, you can start again by saying 'Book appointment'.", True

    # We're in booking flow
    current = state["progress"]
    slots = state["slots"] or {}

    # Validate & store depending on current slot
    if current == "first_name":
        slots["first_name"] = msg
    elif current == "last_name":
        slots["last_name"] = msg
    elif current == "email":
        if not _validate_email(msg):
            return "That doesn't look like a valid email. Please enter a valid email address (e.g. john@example.com).", False
        slots["email"] = msg
    elif current == "phone":
        if not _validate_phone(msg):
            return "That doesn't look like a valid phone number. Please include digits and country code if possible.", False
        slots["phone"] = msg
    elif current == "date":
        d, t = _parse_date_time(msg)
        if not d:
            # maybe user gave just a date string that parser didn't handle; store raw and ask for time
            slots["date"] = msg
        else:
            slots["date"] = d
            # if parser included time, we can also fill time
            if t and "time" not in slots:
                slots["time"] = t
    elif current == "time":
        d, t = _parse_date_time(msg)
        # if parser returns a time, store it
        if t:
            slots["time"] = t
        else:
            slots["time"] = msg

    # compute next slot
    remaining = [s for s in APPOINTMENT_SLOTS if s not in slots]
    if remaining:
        # set next progress slot
        state["slots"] = slots
        state["progress"] = remaining[0]
        set_user_state(user_id, state)
        return prompt_for(remaining[0]), False
    else:
        # all slots filled -> finalize
        state["slots"] = slots
        # keep a copy to pass to the async finalize (we will clear state synchronously)
        set_user_state(user_id, state)
        clear_user_state(user_id)  # remove state immediately (avoid duplicate bookings)
        # The caller should await finalize_booking to send emails (async)
        return {"final_slots": slots}, True  # special marker to indicate finalize required
