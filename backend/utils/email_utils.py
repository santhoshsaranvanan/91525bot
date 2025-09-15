# backend/utils/email_utils.py
import os
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

conf = ConnectionConfig(
    MAIL_USERNAME=os.getenv("SMTP_USERNAME"),
    MAIL_PASSWORD=os.getenv("SMTP_PASSWORD"),
    MAIL_FROM=os.getenv("SMTP_FROM"),
    MAIL_PORT=int(os.getenv("SMTP_PORT", 587)),
    MAIL_SERVER=os.getenv("SMTP_SERVER"),
    MAIL_TLS=True,
    MAIL_SSL=False,
    USE_CREDENTIALS=True,
)

async def send_email(to_emails: list, subject: str, body: str):
    message = MessageSchema(subject=subject, recipients=to_emails, body=body, subtype="html")
    fm = FastMail(conf)
    await fm.send_message(message)
