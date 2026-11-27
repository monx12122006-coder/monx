import os
import csv
import requests

# 👇 Date list inga maathikalam (venum order la)
DATES = ["2026-11-26", "2026-11-25", "2026-11-24"]

cities = [c.strip() for c in input("10 cities (comma vachi): ").split(",")]

hours = list(range(23, -1, -1))   # 23:00 to 00:00
FILE = "weather.csv"

fields = ["city", "country", "date", "time", "temperature_°C", "feels_like_°C",
          "humidity_%", "wind_km/h", "condition"]

codes = {0: "Clear Sky", 1: "Mainly Clear", 2: "Partly Cloudy", 3: "Overcast",
         45: "Fog", 48: "Fog", 51: "Light Drizzle", 53: "Drizzle", 55: "Heavy Drizzle",
         61: "Light Rain", 63: "Rain", 65: "Heavy Rain", 80: "Rain Showers",
         81: "Rain Showers", 82: "Heavy Showers", 95: "Thunderstorm"}

# Pazhaya file la irukkura rows (duplicate varama irukka)
existing = set()
if os.path.exists(FILE):
    with open(FILE, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            existing.add((r["city"], r["date"], r["time"]))

rows = []

for city in cities:
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1}
    ).json()

    if "results" not in geo:
        print(f"❌ {city}: city kedaikala")
        continue

    g = geo["results"][0]

    w = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": g["latitude"],
            "longitude": g["longitude"],
            "hourly": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code",
            "timezone": "auto",
            "start_date": min(DATES),
            "end_date": max(DATES)
        }
    ).json()

    if "hourly" not in w:
        print(f"❌ {city}: {w.get('reason', 'data kedaikala')}")
        continue

    h = w["hourly"]
    # time -> index (e.g. "2026-11-26T09:00" -> 33)
    index_of = {t: n for n, t in enumerate(h["time"])}

    count = 0
    for day in DATES:
        for hour in hours:
            t = f"{day}T{hour:02d}:00"
            if t not in index_of:
                continue
            i = index_of[t]

            if (g["name"], day, f"{hour:02d}:00") in existing:
                continue   # already file la irukku

            rows.append({
                "city": g["name"],
                "country": g.get("country_code", ""),
                "date": day,
                "time": f"{hour:02d}:00",
                "temperature_°C": h["temperature_2m"][i],
                "feels_like_°C": h["apparent_temperature"][i],
                "humidity_%": h["relative_humidity_2m"][i],
                "wind_km/h": h["wind_speed_10m"][i],
                "condition": codes.get(h["weather_code"][i], "Unknown"),
            })
            count += 1
    print(f"✅ {g['name']}: {count} rows")

if rows:
    new_file = not os.path.exists(FILE)
    with open(FILE, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if new_file:
            writer.writeheader()
        writer.writerows(rows)
    print(f"\n📁 {len(rows)} rows {FILE} la save aachu!")
else:
    print("Puthusa save panna data illa.")