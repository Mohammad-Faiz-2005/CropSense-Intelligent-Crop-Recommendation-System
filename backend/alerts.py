# 
# CropSense  Weather Alert System Module
# Generates, stores & manages farming weather alerts
# 

import logging
from datetime import datetime
from bson import ObjectId
from fastapi import HTTPException, status
from typing import Optional

from database import alerts_collection, users_collection
from weather import check_weather_alerts

#  Logger Setup 
logger = logging.getLogger(__name__)

#  Alert Severity Colors 
SEVERITY_CONFIG = {
    "low"    : {"color": "#22c55e", "icon": "ℹ️",  "priority": 1},
    "medium" : {"color": "#f59e0b", "icon": "",  "priority": 2},
    "high"   : {"color": "#ef4444", "icon": "🚨",  "priority": 3},
}

#  Alert Type Messages 
ALERT_MESSAGES = {
    "heavy_rain"    : {
        "title"  : "Heavy Rain Warning",
        "advice" : [
            "Delay sowing for at least 3 days",
            "Ensure proper field drainage",
            "Protect harvested crops from moisture",
            "Avoid applying fertilizers before rain"
        ]
    },
    "cold_wave"     : {
        "title"  : "Cold Wave Warning",
        "advice" : [
            "Avoid planting cold-sensitive crops",
            "Use frost protection covers if available",
            "Irrigate fields before expected frost",
            "Harvest mature crops immediately"
        ]
    },
    "heat_wave"     : {
        "title"  : "Heat Wave Warning",
        "advice" : [
            "Increase irrigation frequency",
            "Avoid sowing during peak afternoon heat",
            "Provide shade for nursery seedlings",
            "Use mulching to retain soil moisture"
        ]
    },
    "high_humidity" : {
        "title"  : "High Humidity Warning",
        "advice" : [
            "Watch for fungal disease outbreaks",
            "Ensure proper crop spacing for airflow",
            "Apply preventive fungicide if needed",
            "Avoid overhead irrigation"
        ]
    },
    "drought"       : {
        "title"  : "Drought Risk Warning",
        "advice" : [
            "Arrange irrigation immediately",
            "Choose drought-resistant crop varieties",
            "Use drip irrigation to conserve water",
            "Apply mulching to reduce evaporation"
        ]
    }
}


#  Generate Alerts for Farmer 
async def generate_farmer_alerts(
    farmer_id : str,
    location  : str
) -> list:
    """
    Generate weather alerts for a farmer based on location.
    Checks 7-day forecast and creates alerts in MongoDB.
    """
    try:
        # Validate farmer exists
        farmer = users_collection.find_one({"_id": ObjectId(farmer_id)})
        if not farmer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Farmer not found"
            )

        # Fetch weather alerts from weather module
        weather_alerts = await check_weather_alerts(location)

        if not weather_alerts:
            logger.info(f" No alerts for farmer: {farmer_id}")
            return []

        # Save alerts to MongoDB
        saved_alerts = []
        for alert in weather_alerts:
            alert_type   = alert.get("alert_type", "unknown")
            alert_config = ALERT_MESSAGES.get(alert_type, {})
            severity     = alert.get("severity", "low")
            severity_cfg = SEVERITY_CONFIG.get(severity, {})

            # Build alert document
            alert_doc = {
                "farmer_id"  : farmer_id,
                "location"   : location,
                "alert_type" : alert_type,
                "title"      : alert_config.get("title", "Weather Alert"),
                "severity"   : severity,
                "color"      : severity_cfg.get("color", "#000000"),
                "icon"       : severity_cfg.get("icon",  ""),
                "priority"   : severity_cfg.get("priority", 1),
                "message"    : alert.get("message", ""),
                "advice"     : alert_config.get("advice", []),
                "date"       : alert.get("date", ""),
                "is_read"    : False,
                "created_at" : datetime.utcnow()
            }

            # Check if same alert already exists today
            existing = alerts_collection.find_one({
                "farmer_id"  : farmer_id,
                "alert_type" : alert_type,
                "date"       : alert.get("date", ""),
                "is_read"    : False
            })

            # Only save if not duplicate
            if not existing:
                result = alerts_collection.insert_one(alert_doc)
                alert_doc["_id"] = str(result.inserted_id)
                saved_alerts.append(alert_doc)
                logger.info(f" Alert saved: {alert_type} for farmer: {farmer_id}")
            else:
                logger.info(f" Duplicate alert skipped: {alert_type}")

        return saved_alerts

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Alert generation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate alerts"
        )


#  Get All Alerts for Farmer 
async def get_farmer_alerts(
    farmer_id  : str,
    unread_only: bool = False,
    limit      : int  = 20
) -> list:
    """Get all alerts for a specific farmer"""
    try:
        # Build query
        query = {"farmer_id": farmer_id}
        if unread_only:
            query["is_read"] = False

        # Fetch from MongoDB
        alerts = list(
            alerts_collection.find(query)
            .sort("created_at", -1)
            .limit(limit)
        )

        # Format response
        formatted = []
        for alert in alerts:
            formatted.append({
                "alert_id"  : str(alert["_id"]),
                "farmer_id" : alert.get("farmer_id", ""),
                "location"  : alert.get("location", ""),
                "alert_type": alert.get("alert_type", ""),
                "title"     : alert.get("title", ""),
                "severity"  : alert.get("severity", ""),
                "color"     : alert.get("color", ""),
                "icon"      : alert.get("icon", ""),
                "priority"  : alert.get("priority", 1),
                "message"   : alert.get("message", ""),
                "advice"    : alert.get("advice", []),
                "date"      : alert.get("date", ""),
                "is_read"   : alert.get("is_read", False),
                "created_at": alert.get("created_at", datetime.utcnow()).isoformat()
            })

        # Sort by priority (high first)
        formatted.sort(key=lambda x: x["priority"], reverse=True)

        logger.info(f" Fetched {len(formatted)} alerts for farmer: {farmer_id}")
        return formatted

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Get alerts error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch alerts"
        )


#  Mark Alert as Read 
async def mark_alert_read(
    farmer_id : str,
    alert_id  : str
) -> dict:
    """Mark a specific alert as read"""
    try:
        # Validate ObjectId
        if not ObjectId.is_valid(alert_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid alert ID format"
            )

        # Update alert
        result = alerts_collection.update_one(
            {
                "_id"      : ObjectId(alert_id),
                "farmer_id": farmer_id
            },
            {"$set": {"is_read": True, "read_at": datetime.utcnow()}}
        )

        if result.matched_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Alert not found"
            )

        logger.info(f" Alert marked as read: {alert_id}")
        return {"message": "Alert marked as read", "alert_id": alert_id}

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Mark alert read error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark alert as read"
        )


#  Mark All Alerts as Read 
async def mark_all_alerts_read(farmer_id: str) -> dict:
    """Mark all alerts as read for a farmer"""
    try:
        result = alerts_collection.update_many(
            {"farmer_id": farmer_id, "is_read": False},
            {"$set": {"is_read": True, "read_at": datetime.utcnow()}}
        )

        logger.info(f" {result.modified_count} alerts marked as read for: {farmer_id}")
        return {
            "message"       : "All alerts marked as read",
            "updated_count" : result.modified_count
        }

    except Exception as e:
        logger.error(f" Mark all read error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark alerts as read"
        )


#  Get Unread Alert Count 
async def get_unread_count(farmer_id: str) -> dict:
    """Get count of unread alerts for navbar badge"""
    try:
        count = alerts_collection.count_documents({
            "farmer_id": farmer_id,
            "is_read"  : False
        })

        return {"unread_count": count}

    except Exception as e:
        logger.error(f" Unread count error: {str(e)}")
        return {"unread_count": 0}


#  Delete Old Alerts 
async def delete_old_alerts(farmer_id: str, days: int = 30) -> dict:
    """Delete alerts older than specified days"""
    try:
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)

        result = alerts_collection.delete_many({
            "farmer_id" : farmer_id,
            "is_read"   : True,
            "created_at": {"$lt": cutoff_date}
        })

        logger.info(f" Deleted {result.deleted_count} old alerts for: {farmer_id}")
        return {
            "message"      : f"Deleted alerts older than {days} days",
            "deleted_count": result.deleted_count
        }

    except Exception as e:
        logger.error(f" Delete old alerts error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete old alerts"
        )


#  Get Alert Summary for Dashboard 
async def get_alert_summary(farmer_id: str) -> dict:
    """Get alert summary for farmer dashboard"""
    try:
        total    = alerts_collection.count_documents({"farmer_id": farmer_id})
        unread   = alerts_collection.count_documents({"farmer_id": farmer_id, "is_read": False})
        high     = alerts_collection.count_documents({"farmer_id": farmer_id, "severity": "high",   "is_read": False})
        medium   = alerts_collection.count_documents({"farmer_id": farmer_id, "severity": "medium", "is_read": False})
        low      = alerts_collection.count_documents({"farmer_id": farmer_id, "severity": "low",    "is_read": False})

        # Get latest unread alert
        latest = alerts_collection.find_one(
            {"farmer_id": farmer_id, "is_read": False},
            sort=[("priority", -1), ("created_at", -1)]
        )

        return {
            "total_alerts"  : total,
            "unread_alerts" : unread,
            "high_severity" : high,
            "medium_severity": medium,
            "low_severity"  : low,
            "latest_alert"  : {
                "title"    : latest.get("title", ""),
                "message"  : latest.get("message", ""),
                "severity" : latest.get("severity", ""),
                "icon"     : latest.get("icon", "")
            } if latest else None
        }

    except Exception as e:
        logger.error(f" Alert summary error: {str(e)}")
        return {
            "total_alerts"   : 0,
            "unread_alerts"  : 0,
            "high_severity"  : 0,
            "medium_severity": 0,
            "low_severity"   : 0,
            "latest_alert"   : None
        }