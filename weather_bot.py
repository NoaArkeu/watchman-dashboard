import datetime
from urllib.parse import quote
import requests

CITIES = [
    ("Berlin", "🇩🇪"),
    ("Paris", "🇫🇷"),
    ("London", "🇬🇧"),
    ("Rome", "🇮🇹"),
    ("Warsaw", "🇵🇱"),
]

HEADERS = {"User-Agent": "watchman-dashboard/1.0"}


def weather_emoji(desc: str) -> str:
    text = desc.lower()
    if "thunder" in text or "storm" in text:
        return "⛈️"
    if "snow" in text or "sleet" in text or "blizzard" in text:
        return "❄️"
    if "heavy rain" in text or "downpour" in text:
        return "🌧️"
    if "rain" in text or "drizzle" in text or "shower" in text:
        return "🌦️"
    if "fog" in text or "mist" in text or "haze" in text:
        return "🌫️"
    if "overcast" in text or "cloudy" in text:
        return "☁️"
    if "partly" in text:
        return "⛅"
    if "clear" in text or "sunny" in text:
        return "☀️"
    return "🌤️"


def get_weather(city: str) -> dict | None:
    try:
        res = requests.get(
            f"https://wttr.in/{city}?format=j1",
            headers=HEADERS,
            timeout=15,
        )
        res.raise_for_status()
        current = res.json()["current_condition"][0]
        desc = current["weatherDesc"][0]["value"].strip()
        return {
            "emoji": weather_emoji(desc),
            "desc": desc,
            "temp_c": current["temp_C"],
            "temp_f": current["temp_F"],
            "feels_c": current["FeelsLikeC"],
            "humidity": current["humidity"],
            "wind": current["windspeedKmph"],
        }
    except Exception:
        return None


def build_readme() -> str:
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    timestamp = now_utc.strftime("%Y-%m-%d %H:%M UTC")
    badge_time = quote(timestamp.replace("-", "--"))

    lines = [
        '<div align="center">',
        "",
        "# 🌍 Watchman Dashboard",
        "",
        "Automated hourly weather monitor powered by GitHub Actions & Python.",
        "",
        f"[![Hourly Update](https://github.com/NoaArkeu/watchman-dashboard/actions/workflows/update.yml/badge.svg)](https://github.com/NoaArkeu/watchman-dashboard/actions/workflows/update.yml) "
        "![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat&logo=python&logoColor=white) "
        f"![Last Update](https://img.shields.io/badge/Updated-{badge_time}-2ea44f?style=flat)",
        "",
        "</div>",
        "",
        "---",
        "",
        "### 🌤️ European Cities Weather",
        "",
        "| City | Condition | Temp | Feels Like | Humidity | Wind |",
        "| :--- | :--- | :---: | :---: | :---: | :---: |",
    ]

    for city, flag in CITIES:
        data = get_weather(city)
        if data:
            lines.append(
                f"| {flag} **{city}** | {data['emoji']} {data['desc']} | "
                f"`{data['temp_c']}°C` ({data['temp_f']}°F) | "
                f"`{data['feels_c']}°C` | "
                f"{data['humidity']}% | "
                f"{data['wind']} km/h |"
            )
        else:
            lines.append(f"| {flag} **{city}** | ⚠️ Unavailable | — | — | — | — |")

    lines.extend([
        "",
        "---",
        "",
        '<div align="center">',
        "",
        f"<sub>Last updated at <code>{timestamp}</code> · Built by <a href=\"https://github.com/NoaArkeu\">NoaArkeu</a></sub>",
        "",
        "</div>",
        "",
    ])

    return "\n".join(lines)


if __name__ == "__main__":
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(build_readme())
