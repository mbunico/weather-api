import requests
import os
from datetime import datetime
from collections import defaultdict
from fastapi import HTTPException
from dotenv import load_dotenv
from services.cache_service import get_cached, set_cache


load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")

GEO_URL = "http://api.openweathermap.org/geo/1.0/direct"
CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"


def get_weather(city: str):

    cached = get_cached(city)
    if cached:
        return cached

    geo_resp = requests.get(
        GEO_URL,
        params={"q": city, "limit": 1, "appid": API_KEY}
    )

    if geo_resp.status_code != 200 or not geo_resp.json():
        raise HTTPException(404, "City not found")

    loc = geo_resp.json()[0]
    lat, lon = loc["lat"], loc["lon"]
    name, country = loc["name"], loc["country"]

    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY,
        "units": "metric"
    }

    curr = requests.get(CURRENT_URL, params=params).json()
    forecast_data = requests.get(FORECAST_URL, params=params).json()

    daily_forecast = []

    if forecast_data.get("list"):
        daily = defaultdict(list)

        for item in forecast_data["list"]:
            dt = datetime.fromtimestamp(item["dt"]).date()
            daily[dt].append(item)

        today = datetime.today().date()

        for d, items in sorted(daily.items()):
            if d <= today:
                continue

            temps = [i["main"]["temp"] for i in items]
            descs = [i["weather"][0]["description"] for i in items]
            icons = [i["weather"][0]["icon"] for i in items]

            daily_forecast.append({
                "day": d.strftime("%A"),
                "temp_min": min(temps),
                "temp_max": max(temps),
                "description": max(set(descs), key=descs.count),
                "icon": max(set(icons), key=icons.count)
            })

            if len(daily_forecast) == 5:
                break

    response_data = {
        **curr,
        "name": name,
        "sys": {"country": country},
        "forecast": daily_forecast
    }

    set_cache(city, response_data)

    return response_data
