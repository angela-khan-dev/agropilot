import requests

def get_weather(city: str) -> dict:
    """Get the 7-day weather forecast for a city in Pakistan.
    Use this to decide the best day for spraying, irrigation or harvesting.

    Args:
        city: City or town name in English, e.g. "Multan".
    """
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=10,
    ).json()
    if not geo.get("results"):
        return {"error": f"City '{city}' not found"}

    place = geo["results"][0]
    data = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "daily": "temperature_2m_max,temperature_2m_min,"
                     "precipitation_probability_max,precipitation_sum",
            "timezone": "auto",
            "forecast_days": 7,
        },
        timeout=10,
    ).json()["daily"]

    days = []
    for i, date in enumerate(data["time"]):
        days.append({
            "date": date,
            "max_temp_c": data["temperature_2m_max"][i],
            "min_temp_c": data["temperature_2m_min"][i],
            "rain_chance_percent": data["precipitation_probability_max"][i],
            "rain_mm": data["precipitation_sum"][i],
        })
    return {"city": place["name"], "forecast": days}