# 
# CropSense  Weather Module
# Fetches real-time weather & 7-day forecast using Open-Meteo
# No API key required  completely free service
# 

import httpx
import logging
from fastapi import HTTPException, status
from datetime import datetime
from typing import Optional

#  Logger Setup 
logger = logging.getLogger(__name__)

#  API URLs 
GEOCODING_URL    = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL      = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_SECONDS  = 10

#  Weather Code Descriptions 
WEATHER_CODES = {
    0  : "Clear sky",
    1  : "Mainly clear",
    2  : "Partly cloudy",
    3  : "Overcast",
    45 : "Foggy",
    48 : "Icy fog",
    51 : "Light drizzle",
    53 : "Moderate drizzle",
    55 : "Heavy drizzle",
    61 : "Slight rain",
    63 : "Moderate rain",
    65 : "Heavy rain",
    71 : "Slight snow",
    73 : "Moderate snow",
    75 : "Heavy snow",
    80 : "Slight showers",
    81 : "Moderate showers",
    82 : "Heavy showers",
    95 : "Thunderstorm",
    99 : "Thunderstorm with hail"
}

#  Farming Risk Thresholds 
ALERT_THRESHOLDS = {
    "heavy_rain"    : {"rainfall": 50,  "message": "Heavy rain expected"},
    "cold_wave"     : {"temp_min": 10,  "message": "Cold wave expected"},
    "heat_wave"     : {"temp_max": 42,  "message": "Heat wave expected"},
    "high_humidity" : {"humidity": 90,  "message": "Very high humidity"},
    "drought"       : {"no_rain_days": 14, "message": "Drought risk"}
}


#  Geocoding  Location to Coordinates 
async def get_coordinates(location: str) -> dict:
    """Convert city/village name to latitude & longitude"""
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
            response = await client.get(
                GEOCODING_URL,
                params={
                    "name"         : location,
                    "count"        : 1,
                    "language"     : "en",
                    "format"       : "json"
                }
            )
            response.raise_for_status()
            data = response.json()

            if not data.get("results"):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Location '{location}' not found  try a nearby city name"
                )

            result = data["results"][0]
            logger.info(f" Coordinates found for: {location}")

            return {
                "name"      : result.get("name", location),
                "latitude"  : result.get("latitude"),
                "longitude" : result.get("longitude"),
                "country"   : result.get("country", ""),
                "state"     : result.get("admin1", "")
            }

    except HTTPException:
        raise

    except httpx.TimeoutException:
        logger.error(f" Geocoding timeout for: {location}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Weather service timeout  please try again"
        )

    except httpx.HTTPStatusError as e:
        logger.error(f" Geocoding HTTP error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Weather service unavailable"
        )

    except Exception as e:
        logger.error(f" Geocoding error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch location coordinates"
        )


#  Current Weather 
async def get_current_weather(location: str) -> dict:
    """Fetch current weather for a location"""
    try:
        # Get coordinates
        coords = await get_coordinates(location)
        lat    = coords["latitude"]
        lon    = coords["longitude"]

        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
            response = await client.get(
                WEATHER_URL,
                params={
                    "latitude"              : lat,
                    "longitude"             : lon,
                    "current"               : [
                        "temperature_2m",
                        "relative_humidity_2m",
                        "apparent_temperature",
                        "precipitation",
                        "weather_code",
                        "wind_speed_10m"
                    ],
                    "daily"                 : ["precipitation_sum"],
                    "timezone"              : "Asia/Kolkata",
                    "forecast_days"         : 1
                }
            )
            response.raise_for_status()
            data    = response.json()
            current = data.get("current", {})

            # Calculate annual rainfall estimate
            # (multiply daily average by 365)
            daily_rain   = data.get("daily", {}).get("precipitation_sum", [0])
            avg_daily    = sum(daily_rain) / len(daily_rain) if daily_rain else 0
            annual_rain  = round(avg_daily * 365, 2)

            weather_code = current.get("weather_code", 0)
            result       = {
                "location"    : coords["name"],
                "state"       : coords["state"],
                "country"     : coords["country"],
                "latitude"    : lat,
                "longitude"   : lon,
                "temperature" : round(current.get("temperature_2m", 0), 1),
                "humidity"    : round(current.get("relative_humidity_2m", 0), 1),
                "rainfall"    : annual_rain,
                "feels_like"  : round(current.get("apparent_temperature", 0), 1),
                "wind_speed"  : round(current.get("wind_speed_10m", 0), 1),
                "precipitation": round(current.get("precipitation", 0), 1),
                "description" : WEATHER_CODES.get(weather_code, "Unknown"),
                "fetched_at"  : datetime.utcnow().isoformat()
            }

            logger.info(f" Weather fetched for: {location}")
            return result

    except HTTPException:
        raise

    except httpx.TimeoutException:
        logger.error(f" Weather fetch timeout for: {location}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Weather service timeout  please try again"
        )

    except Exception as e:
        logger.error(f" Weather fetch error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch weather data"
        )


#  7-Day Forecast 
async def get_weather_forecast(location: str) -> list:
    """Fetch 7-day weather forecast for a location"""
    try:
        coords = await get_coordinates(location)
        lat    = coords["latitude"]
        lon    = coords["longitude"]

        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
            response = await client.get(
                WEATHER_URL,
                params={
                    "latitude"      : lat,
                    "longitude"     : lon,
                    "daily"         : [
                        "temperature_2m_max",
                        "temperature_2m_min",
                        "relative_humidity_2m_max",
                        "precipitation_sum",
                        "weather_code"
                    ],
                    "timezone"      : "Asia/Kolkata",
                    "forecast_days" : 7
                }
            )
            response.raise_for_status()
            data  = response.json()
            daily = data.get("daily", {})

            forecast = []
            dates    = daily.get("time", [])

            for i, date in enumerate(dates):
                weather_code = daily.get("weather_code", [0])[i] if i < len(daily.get("weather_code", [])) else 0
                forecast.append({
                    "date"       : date,
                    "max_temp"   : round(daily.get("temperature_2m_max",        [0])[i], 1),
                    "min_temp"   : round(daily.get("temperature_2m_min",        [0])[i], 1),
                    "humidity"   : round(daily.get("relative_humidity_2m_max",  [0])[i], 1),
                    "rainfall"   : round(daily.get("precipitation_sum",         [0])[i], 1),
                    "description": WEATHER_CODES.get(weather_code, "Unknown")
                })

            logger.info(f" 7-day forecast fetched for: {location}")
            return forecast

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Forecast fetch error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch weather forecast"
        )


#  Check Weather Alerts 
async def check_weather_alerts(location: str) -> list:
    """Check 7-day forecast for farming risk alerts"""
    try:
        forecast = await get_weather_forecast(location)
        alerts   = []

        no_rain_days = 0

        for day in forecast:
            date     = day["date"]
            max_temp = day["max_temp"]
            min_temp = day["min_temp"]
            humidity = day["humidity"]
            rainfall = day["rainfall"]

            # Heavy rain alert
            if rainfall >= ALERT_THRESHOLDS["heavy_rain"]["rainfall"]:
                alerts.append({
                    "alert_type" : "heavy_rain",
                    "severity"   : "high",
                    "date"       : date,
                    "message"    : f"Heavy rain expected on {date} ({rainfall}mm)",
                    "advice"     : "Delay sowing  protect crops from waterlogging"
                })

            # Cold wave alert
            if min_temp <= ALERT_THRESHOLDS["cold_wave"]["temp_min"]:
                alerts.append({
                    "alert_type" : "cold_wave",
                    "severity"   : "medium",
                    "date"       : date,
                    "message"    : f"Cold wave expected on {date} (Min: {min_temp}°C)",
                    "advice"     : "Avoid planting sensitive crops  use frost protection"
                })

            # Heat wave alert
            if max_temp >= ALERT_THRESHOLDS["heat_wave"]["temp_max"]:
                alerts.append({
                    "alert_type" : "heat_wave",
                    "severity"   : "high",
                    "date"       : date,
                    "message"    : f"Heat wave expected on {date} (Max: {max_temp}°C)",
                    "advice"     : "Increase irrigation frequency  avoid afternoon sowing"
                })

            # High humidity alert
            if humidity >= ALERT_THRESHOLDS["high_humidity"]["humidity"]:
                alerts.append({
                    "alert_type" : "high_humidity",
                    "severity"   : "medium",
                    "date"       : date,
                    "message"    : f"Very high humidity on {date} ({humidity}%)",
                    "advice"     : "Watch for fungal diseases  ensure proper drainage"
                })

            # Drought tracking
            if rainfall == 0:
                no_rain_days += 1
            else:
                no_rain_days = 0

            # Drought alert
            if no_rain_days >= ALERT_THRESHOLDS["drought"]["no_rain_days"]:
                alerts.append({
                    "alert_type" : "drought",
                    "severity"   : "high",
                    "date"       : date,
                    "message"    : f"No rain for {no_rain_days} days  drought risk",
                    "advice"     : "Arrange irrigation immediately  choose drought resistant crops"
                })

        logger.info(f" Alert check complete: {len(alerts)} alerts for {location}")
        return alerts

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Alert check error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to check weather alerts"
        )