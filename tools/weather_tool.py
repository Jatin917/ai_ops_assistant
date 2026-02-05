import os
import httpx

WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


async def get_weather(city: str) -> dict:
    api_key = os.getenv("WEATHER_API_KEY")
    params = {"q": city, "appid": api_key, "units": "metric"}
    async with httpx.AsyncClient() as client:
        res = await client.get(WEATHER_URL, params=params)
        res.raise_for_status()
        data = res.json()
    return {
        "city": city,
        "temperature": data["main"]["temp"],
        "condition": data["weather"][0]["description"],
    }
