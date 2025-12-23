# backend/utils/cache.py

import redis
import json
from datetime import timedelta

r = redis.Redis(host='localhost', port=6379)

def cache_get(key):
    data = r.get(key)
    return json.loads(data) if data else None

def cache_set(key, value, expiry=3600):
    r.setex(key, timedelta(seconds=expiry), json.dumps(value))
