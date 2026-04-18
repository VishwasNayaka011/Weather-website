# SkyPulse — Python Weather App

A sleek Flask web app that shows real-time weather using **Open-Meteo** (no API key needed!).

## Features
- 🌡️ Current temperature, feels-like, humidity, wind, pressure, visibility
- 🕐 24-hour hourly forecast
- 📅 7-day forecast with min/max temperature bars
- 🌍 City search with geocoding
- 💨 Wind direction compass
- 🎨 Beautiful dark UI with animated background

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
python app.py
```

### 3. Open in browser
```
http://127.0.0.1:5000
```

## Project Structure
```
weather_app/
├── app.py              # Flask backend
├── requirements.txt    # Dependencies
├── README.md
└── templates/
    └── index.html      # Frontend UI
```

## How it works
1. User types a city name
2. Flask calls **Open-Meteo Geocoding API** to get lat/lon
3. Flask calls **Open-Meteo Forecast API** for weather data
4. Data is returned as JSON to the frontend
5. JavaScript renders the beautiful UI

## API Used
- [Open-Meteo](https://open-meteo.com/) — Free, no API key required