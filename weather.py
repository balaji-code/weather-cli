import httpx
import asyncio
import json
import os 
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

APP_NAME = os.getenv("APP_NAME", "Weather CLI")
VERSION = os.getenv("APP_VERSION", "1.0.0")
HISTORY_FILE = "weather_history.json"

WEATHER_CODES = {
    0: "Clear sky ☀️",
    1: "Mainly clear 🌤️",
    2: "Partly cloudy ⛅",
    3: "Overcast ☁️",
    45: "Foggy 🌫️",
    51: "Light drizzle 🌦️",
    61: "Slight rain 🌧️",
    80: "Rain showers 🌦️",
    95: "Thunderstorm ⛈️"
}


async def fetch_weather(city, lat, lon):
          url = "https://api.open-meteo.com/v1/forecast"
          params = {
              "latitude": lat,
              "longitude": lon,
              "current_weather": True,
              "hourly": "temperature_2m",
              "forecast_days": 1
}

          try:
              async with httpx.AsyncClient() as client:
                  response = await client.get(url, params=params, timeout=10)
                  response.raise_for_status() 
                  return response.json()
          except httpx.TimeoutException:
              print(f"Timeout fetching {city}!")
              return None
          except Exception as e:
              print(f"Error fetching {city}: {e}")
              return None

async def get_coordinates(city):
   url = "https://geocoding-api.open-meteo.com/v1/search"
   params = {"name": city, "count": 1, "language": "en", "format": "json"}

   try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            results = data.get("results", [])
            if not results:
                print(f"City{city} not found!")
                return None,None
            location = results[0]   
            return location.get("latitude"), location.get("longitude")

   except httpx.TimeoutException:      
    print(f"Timeout fetching coordinates for {city}!")
    return None,None
   except Exception as e:
    print(f"Error fetching coordinates for {city}: {e}")
    return None,None   

def get_weather_description(code):
    return WEATHER_CODES.get(code, f"Unknown {code}")


def display_weather(city, weather_data):
    current = weather_data.get("current_weather", {})
    hourly_times = weather_data.get("hourly", {}).get("time", [])
    hourly_temps = weather_data.get("hourly", {}).get("temperature_2m", [])

    print(f"\n{'='*48}")
    print(f"  🌍 {city.title()} — Weather Report")
    print(f"{'='*48}")
    print(f"  Temperature:  {current.get('temperature', 'N/A')}°C")
    print(f"  Wind Speed:   {current.get('windspeed', 'N/A')} km/h")
    print(f"  Direction:    {current.get('winddirection', 'N/A')}°")
    print(f"  Condition:    {get_weather_description(current.get('weathercode', -1))}")
    print(f"  Is Day:       {'Yes ☀️' if current.get('is_day') == 1 else 'No 🌙'}")
    print(f"  Time:         {current.get('time', 'N/A')}")

    if hourly_times and hourly_temps:
        print(f"\n  📅 Next 5 Hours:")
        for hour_time, hour_temp in zip(hourly_times[:5], hourly_temps[:5]):
            print(f"     {hour_time}  →  {hour_temp}°C")

    print(f"{'='*48}\n")
    
def load_history():
    try:
        with open(HISTORY_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []


def save_to_history(city, weather_data):
    history = load_history()
    current = weather_data.get("current_weather", {})
    entry = {
        "city": city.title(),
        "temperature": current.get("temperature"),
        "condition": get_weather_description(current.get("weathercode", -1)),
        "checked_at": str(datetime.now())[:16]
    }
    history.append(entry)
    with open(HISTORY_FILE, "w") as file:
        json.dump(history, file, indent=4)

def show_history():
    history = load_history()
    if not history:
        print("\n📜 No search history yet!\n")
        return
    print(f"\n{'='*48}")
    print(f"  📜 Recent Searches (last 5)")
    print(f"{'='*48}")
    for i, entry in enumerate(history[-5:], start=1):
        print(f"  {i}. {entry['city']:<15} {entry['temperature']}°C  {entry['condition']}")
        print(f"     🕐 {entry['checked_at']}")
    print(f"{'='*48}\n")


async def check_city(city):
    print(f"\n🔍 Looking up {city.title()}...")
    lat, lon = await get_coordinates(city)
    if lat and lon:
        print(f"📍 Found: {lat:.2f}°N, {lon:.2f}°E")
        weather = await fetch_weather(city, lat, lon)
        if weather:
            display_weather(city, weather)
            save_to_history(city, weather)


async def check_multiple_cities(cities):
    print(f"\n🔍 Fetching weather for {len(cities)} cities concurrently...")
    tasks = []
    for city_data in cities:
        city, lat, lon = city_data
        tasks.append(fetch_weather(city, lat, lon))

    results = await asyncio.gather(*tasks)

    print(f"\n{'='*48}")
    print(f"  🌍 Multi-City Weather Report")
    print(f"{'='*48}")
    for city_data, weather in zip(cities, results):
        city = city_data[0]
        if weather:
            current = weather.get("current_weather", {})
            temp = current.get("temperature", "N/A")
            code = current.get("weathercode", -1)
            condition = get_weather_description(code)
            print(f"  {city:<15} {temp}°C  {condition}")
            save_to_history(city, weather)
    print(f"{'='*48}\n")

# ─────────────────────────────────────
# CLI MENU
# ─────────────────────────────────────

async def main():
    print(f"\n🌤️  Welcome to {APP_NAME} v{VERSION}")
    print(f"{'='*48}")

    while True:
        print("\nWhat would you like to do?")
        print("1. Check weather for a city")
        print("2. Compare multiple cities")
        print("3. View search history")
        print("4. Exit")

        choice = input("\nEnter choice (1-4): ").strip()

        if choice == "1":
            city = input("Enter city name: ").strip()
            if not city:
                print("❌ City name cannot be empty!")
                continue
            await check_city(city)

        elif choice == "2":
            # Pre-loaded cities for quick comparison
            cities = [
                ("Hyderabad", 17.4, 78.4),
                ("Mumbai", 19.1, 72.9),
                ("Delhi", 28.6, 77.2),
                ("Bangalore", 12.9, 77.6),
                ("Chennai", 13.1, 80.3)
            ]
            await check_multiple_cities(cities)

        elif choice == "3":
            show_history()

        elif choice == "4":
            print("\n👋 Goodbye!\n")
            break

        else:
            print("❌ Invalid choice! Enter 1-4.")


if __name__ == "__main__":
    asyncio.run(main())



          