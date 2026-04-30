# 🌤️ Weather CLI

A command-line weather application built with Python and async programming.
Fetches real-time weather data for any city in the world.

---

## 🚀 Features

- Search weather by city name
- Auto geocoding — converts city name to coordinates
- Compare weather across 5 Indian cities simultaneously
- Hourly forecast for next 5 hours
- Search history saved between sessions
- Async concurrent API calls — fast!
- Full error handling

---

## 🛠️ Built With

- Python 3.9
- httpx — async HTTP client
- asyncio — concurrent API calls
- python-dotenv — configuration
- Open-Meteo API — free weather data (no API key needed!)

---

## ⚙️ Setup & Run

1. Clone the repo
   git clone https://github.com/balaji-code/weather-cli.git
   cd weather-cli

2. Create virtual environment
   python3 -m venv .venv
   source .venv/bin/activate

3. Install dependencies
   pip install -r requirements.txt

4. Create .env file
   APP_NAME=WeatherCLI
   VERSION=1.0

5. Run the app
   python weather.py

---

## 📸 Sample Output

🌤️  Welcome to WeatherCLI v1.0
================================================
🌍 Hyderabad — Weather Report
Temperature:  28.5°C
Wind Speed:   12.3 km/h
Condition:    Partly cloudy ⛅
Is Day:       Yes ☀️
📅 Next 5 Hours:
2026-04-23T14:00  →  29.1°C
2026-04-23T15:00  →  28.8°C

---

## 📚 Concepts Practised

- Async/await with asyncio
- Concurrent API calls with asyncio.gather()
- HTTP requests with httpx
- JSON persistence for history
- Environment variables with .env
- CLI application design
- Error handling

---

 👨‍💻 Author
Balaji — AI Engineer in training