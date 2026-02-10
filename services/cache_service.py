from time import time

CACHE_TTL = 600  # 10 minutes
weather_cache = {}

def get_cached(city: str):
    key = city.lower().strip()
    cached = weather_cache.get(key)

    if cached and (time() - cached["timestamp"] < CACHE_TTL):
        return cached["data"]

    return None


def set_cache(city: str, data):
    weather_cache[city.lower().strip()] = {
        "timestamp": time(),
        "data": data
    }
