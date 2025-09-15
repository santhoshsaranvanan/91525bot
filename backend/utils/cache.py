# backend/utils/cache.py
import redis
import json
import hashlib

# Connect to Redis (make sure Redis server is running)
redis_client = redis.Redis(host="localhost", port=6379, db=0)

def make_cache_key(question: str, chat_history: str = "") -> str:
    """
    Create a hash key from question + history so we can cache exact conversations.
    """
    raw_key = f"{question}-{chat_history}"
    return hashlib.sha256(raw_key.encode()).hexdigest()

def get_cached_response(question: str, chat_history: str = ""):
    key = make_cache_key(question, chat_history)
    result = redis_client.get(key)
    if result:
        return json.loads(result)
    return None

def set_cached_response(question: str, chat_history: str, response: dict, ttl: int = 3600):
    key = make_cache_key(question, chat_history)
    redis_client.setex(key, ttl, json.dumps(response))  # expires in 1 hour
