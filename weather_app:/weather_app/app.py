from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

WMO_CODES = {
    0: ("Clear Sky", "☀️"),
    1: ("Mainly Clear", "🌤️"),
    2: ("Partly Cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Foggy", "🌫️"),
    48: ("Icy Fog", "🌫️"),
    51: ("Light Drizzle", "🌦️"),
    53: ("Moderate Drizzle", "🌦️"),
    55: ("Dense Drizzle", "🌧️"),
    61: ("Slight Rain", "🌧️"),
    63: ("Moderate Rain", "🌧️"),
    65: ("Heavy Rain", "🌧️"),
    71: ("Slight Snow", "🌨️"),
    73: ("Moderate Snow", "❄️"),
    75: ("Heavy Snow", "❄️"),
    77: ("Snow Grains", "🌨️"),
    80: ("Slight Showers", "🌦️"),
    81: ("Moderate Showers", "🌧️"),
    82: ("Violent Showers", "⛈️"),
    85: ("Snow Showers", "🌨️"),
    86: ("Heavy Snow Showers", "❄️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm w/ Hail", "⛈️"),
    99: ("Thunderstorm w/ Heavy Hail", "⛈️"),
}


def get_wmo(code):
    return WMO_CODES.get(code, ("Unknown", "🌡️"))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/weather")
def weather():
    city = request.args.get("city", "").strip()
    if not city:
        return jsonify({"error": "Please enter a city name."}), 400

    # Geocode
    geo = requests.get(GEOCODE_URL, params={"name": city, "count": 1, "language": "en", "format": "json"}, timeout=10)
    geo_data = geo.json()
    if not geo_data.get("results"):
        return jsonify({"error": f'City "{city}" not found.'}), 404

    result = geo_data["results"][0]
    lat, lon = result["latitude"], result["longitude"]
    location_name = result["name"]
    country = result.get("country", "")
    timezone = result.get("timezone", "UTC")

    # Fetch weather
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": [
            "temperature_2m", "apparent_temperature", "relative_humidity_2m",
            "wind_speed_10m", "wind_direction_10m", "weather_code",
            "precipitation", "surface_pressure", "visibility",
        ],
        "daily": [
            "weather_code", "temperature_2m_max", "temperature_2m_min",
            "precipitation_sum", "sunrise", "sunset",
        ],
        "hourly": ["temperature_2m", "weather_code"],
        "timezone": timezone,
        "forecast_days": 7,
    }
    w = requests.get(WEATHER_URL, params=params, timeout=10).json()
    cur = w["current"]
    daily = w["daily"]
    hourly = w["hourly"]

    wmo_label, wmo_icon = get_wmo(cur["weather_code"])

    # Build 7-day forecast
    forecast = []
    for i in range(7):
        label, icon = get_wmo(daily["weather_code"][i])
        forecast.append({
            "date": daily["time"][i],
            "icon": icon,
            "label": label,
            "max": round(daily["temperature_2m_max"][i]),
            "min": round(daily["temperature_2m_min"][i]),
            "precip": daily["precipitation_sum"][i],
            "sunrise": daily["sunrise"][i].split("T")[1] if "T" in daily["sunrise"][i] else daily["sunrise"][i],
            "sunset": daily["sunset"][i].split("T")[1] if "T" in daily["sunset"][i] else daily["sunset"][i],
        })

    # Hourly for today (first 24 points)
    hourly_data = []
    for i in range(min(24, len(hourly["time"]))):
        lbl, ico = get_wmo(hourly["weather_code"][i])
        hourly_data.append({
            "time": hourly["time"][i].split("T")[1] if "T" in hourly["time"][i] else hourly["time"][i],
            "temp": round(hourly["temperature_2m"][i]),
            "icon": ico,
        })

    # Wind direction label
    deg = cur["wind_direction_10m"]
    dirs = ["N","NE","E","SE","S","SW","W","NW"]
    wind_dir_label = dirs[round(deg / 45) % 8]

    return jsonify({
        "location": f"{location_name}, {country}",
        "timezone": timezone,
        "current": {
            "temp": round(cur["temperature_2m"]),
            "feels_like": round(cur["apparent_temperature"]),
            "humidity": cur["relative_humidity_2m"],
            "wind_speed": round(cur["wind_speed_10m"]),
            "wind_dir": wind_dir_label,
            "wind_deg": deg,
            "precip": cur["precipitation"],
            "pressure": round(cur["surface_pressure"]),
            "visibility": round(cur.get("visibility", 0) / 1000, 1),
            "icon": wmo_icon,
            "label": wmo_label,
        },
        "forecast": forecast,
        "hourly": hourly_data,
    })


if __name__ == "__main__":
    app.run(debug=True)