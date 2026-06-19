# 
# CropSense  Weather Routes
# Handles current weather & 7-day forecast endpoints
# 

import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import Optional

from auth import get_current_user
from weather import (
    get_current_weather,
    get_weather_forecast,
    get_coordinates,
    check_weather_alerts
)

#  Logger Setup 
logger = logging.getLogger(__name__)

#  Router Setup 
router = APIRouter(
    prefix="/api/weather",
    tags=["Weather"]
)


#  Get Current Weather 
@router.get(
    "/current",
    status_code=status.HTTP_200_OK,
    summary="Get current weather for a location"
)
async def current_weather(
    location     : str  = Query(..., min_length=2, description="City or village name"),
    current_user : dict = Depends(get_current_user)
):
    """
    Fetch real-time weather data for any Indian city or village.
    Returns temperature, humidity, rainfall, wind speed & description.
    Uses Open-Meteo API  completely free, no API key required.
    """
    try:
        # Fetch weather data
        weather = await get_current_weather(location)

        logger.info(f" Weather fetched for: {location}")

        return {
            "message"     : "Weather fetched successfully",
            "location"    : weather.get("location"),
            "state"       : weather.get("state"),
            "country"     : weather.get("country"),
            "latitude"    : weather.get("latitude"),
            "longitude"   : weather.get("longitude"),
            "temperature" : weather.get("temperature"),
            "humidity"    : weather.get("humidity"),
            "rainfall"    : weather.get("rainfall"),
            "feels_like"  : weather.get("feels_like"),
            "wind_speed"  : weather.get("wind_speed"),
            "precipitation": weather.get("precipitation"),
            "description" : weather.get("description"),
            "fetched_at"  : weather.get("fetched_at")
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Current weather route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch weather data"
        )


#  Get 7-Day Forecast 
@router.get(
    "/forecast",
    status_code=status.HTTP_200_OK,
    summary="Get 7-day weather forecast for a location"
)
async def weather_forecast(
    location     : str  = Query(..., min_length=2, description="City or village name"),
    current_user : dict = Depends(get_current_user)
):
    """
    Fetch 7-day weather forecast for any Indian city or village.
    Returns daily max/min temperature, humidity & rainfall.
    Used for farming schedule planning.
    """
    try:
        forecast = await get_weather_forecast(location)

        logger.info(f" Forecast fetched for: {location}")

        return {
            "message"  : "Forecast fetched successfully",
            "location" : location,
            "forecast" : forecast,
            "days"     : len(forecast),
            "fetched_at": datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Forecast route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch forecast"
        )


#  Get Location Coordinates 
@router.get(
    "/coordinates",
    status_code=status.HTTP_200_OK,
    summary="Get coordinates for a location name"
)
async def get_location_coordinates(
    location     : str  = Query(..., min_length=2, description="City or village name"),
    current_user : dict = Depends(get_current_user)
):
    """
    Convert city or village name to latitude & longitude.
    Used for map display and location verification.
    """
    try:
        coords = await get_coordinates(location)

        logger.info(f" Coordinates fetched for: {location}")

        return {
            "message"  : "Coordinates fetched successfully",
            "name"     : coords.get("name"),
            "latitude" : coords.get("latitude"),
            "longitude": coords.get("longitude"),
            "country"  : coords.get("country"),
            "state"    : coords.get("state")
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Coordinates route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch coordinates"
        )


#  Get Weather Alerts 
@router.get(
    "/alerts",
    status_code=status.HTTP_200_OK,
    summary="Get weather-based farming alerts for a location"
)
async def weather_alerts(
    location     : str  = Query(..., min_length=2, description="City or village name"),
    current_user : dict = Depends(get_current_user)
):
    """
    Check 7-day forecast for farming risk alerts.
    Returns alerts for heavy rain, cold wave, heat wave,
    high humidity & drought conditions.
    """
    try:
        alerts = await check_weather_alerts(location)

        logger.info(f" Weather alerts checked for: {location}  {len(alerts)} alerts")

        return {
            "message"      : "Weather alerts fetched successfully",
            "location"     : location,
            "total_alerts" : len(alerts),
            "alerts"       : alerts,
            "fetched_at"   : datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Weather alerts route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch weather alerts"
        )


#  Get Weather Summary 
@router.get(
    "/summary",
    status_code=status.HTTP_200_OK,
    summary="Get complete weather summary for soil input page"
)
async def weather_summary(
    location     : str  = Query(..., min_length=2, description="City or village name"),
    current_user : dict = Depends(get_current_user)
):
    """
    Get complete weather summary combining:
    current weather + 7-day forecast + farming alerts.
    Used on soil input page to show all weather info at once.
    """
    try:
        # Fetch all weather data in parallel
        import asyncio
        weather, forecast, alerts = await asyncio.gather(
            get_current_weather(location),
            get_weather_forecast(location),
            check_weather_alerts(location)
        )

        # Count alerts by severity
        high_alerts   = [a for a in alerts if a.get("severity") == "high"]
        medium_alerts = [a for a in alerts if a.get("severity") == "medium"]
        low_alerts    = [a for a in alerts if a.get("severity") == "low"]

        logger.info(f" Weather summary fetched for: {location}")

        return {
            "message"       : "Weather summary fetched successfully",
            "location"      : weather.get("location"),
            "state"         : weather.get("state"),
            "current"       : {
                "temperature" : weather.get("temperature"),
                "humidity"    : weather.get("humidity"),
                "rainfall"    : weather.get("rainfall"),
                "feels_like"  : weather.get("feels_like"),
                "wind_speed"  : weather.get("wind_speed"),
                "description" : weather.get("description"),
            },
            "forecast"      : forecast,
            "alerts"        : {
                "total"  : len(alerts),
                "high"   : len(high_alerts),
                "medium" : len(medium_alerts),
                "low"    : len(low_alerts),
                "list"   : alerts
            },
            "farming_advice": _get_farming_advice(weather),
            "fetched_at"    : datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Weather summary route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch weather summary"
        )


#  Helper  Farming Advice from Weather 
def _get_farming_advice(weather: dict) -> list:
    """Generate farming advice based on current weather conditions"""
    advice = []

    temp     = weather.get("temperature", 25)
    humidity = weather.get("humidity",    60)
    rainfall = weather.get("rainfall",    100)

    # Temperature advice
    if temp > 40:
        advice.append("🌡️ Very high temperature  increase irrigation frequency")
    elif temp < 10:
        advice.append("🥶 Cold conditions  avoid planting cold-sensitive crops")
    elif 20 <= temp <= 30:
        advice.append(" Ideal temperature range for most crops")

    # Humidity advice
    if humidity > 85:
        advice.append("💧 High humidity  watch for fungal disease outbreaks")
    elif humidity < 30:
        advice.append("🏜️ Low humidity  ensure adequate soil moisture")
    else:
        advice.append(" Good humidity levels for crop growth")

    # Rainfall advice
    if rainfall > 2000:
        advice.append("🌧️ High rainfall area  choose water-tolerant crops")
    elif rainfall < 500:
        advice.append("☀️ Low rainfall area  arrange irrigation or drip system")
    else:
        advice.append(" Adequate rainfall for most crops")

    return advice