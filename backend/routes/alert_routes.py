# 
# CropSense  Alert Routes
# Handles weather alert generation, fetching & management
# 

import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import Optional

from auth import get_current_farmer, get_current_user
from alerts import (
    generate_farmer_alerts,
    get_farmer_alerts,
    mark_alert_read,
    mark_all_alerts_read,
    get_unread_count,
    delete_old_alerts,
    get_alert_summary
)

#  Logger Setup 
logger = logging.getLogger(__name__)

#  Router Setup 
router = APIRouter(
    prefix="/api/alerts",
    tags=["Alerts"]
)


#  Generate Alerts 
@router.post(
    "/generate",
    status_code=status.HTTP_201_CREATED,
    summary="Generate weather alerts for farmer location"
)
async def generate_alerts(
    data         : dict,
    current_user : dict = Depends(get_current_farmer)
):
    """
    Generate weather alerts for a farmer based on location.
    Checks 7-day forecast for farming risks.
    Saves new alerts to MongoDB  skips duplicates.
    """
    try:
        farmer_id = str(current_user["_id"])
        location  = data.get("location", "").strip()

        #  Validate Location 
        if not location:
            location = current_user.get("location", "")

        if not location:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Location is required to generate alerts"
            )

        #  Generate Alerts 
        new_alerts = await generate_farmer_alerts(
            farmer_id = farmer_id,
            location  = location
        )

        logger.info(
            f" {len(new_alerts)} new alerts generated "
            f"for farmer: {farmer_id}"
        )

        return {
            "message"      : f"{len(new_alerts)} new alerts generated",
            "farmer_id"    : farmer_id,
            "location"     : location,
            "new_alerts"   : len(new_alerts),
            "alerts"       : new_alerts,
            "generated_at" : datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Generate alerts route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate alerts"
        )


#  Get All Alerts 
@router.get(
    "/all",
    status_code=status.HTTP_200_OK,
    summary="Get all alerts for current farmer"
)
async def get_all_alerts(
    current_user : dict = Depends(get_current_farmer),
    unread_only  : bool = Query(default=False),
    limit        : int  = Query(default=20, ge=1, le=100),
):
    """
    Get all weather alerts for the current farmer.
    Sorted by priority (high first) then by date.
    Optional filter for unread alerts only.
    """
    try:
        farmer_id = str(current_user["_id"])

        alerts = await get_farmer_alerts(
            farmer_id   = farmer_id,
            unread_only = unread_only,
            limit       = limit
        )

        logger.info(
            f" {len(alerts)} alerts fetched "
            f"for farmer: {farmer_id}"
        )

        return {
            "message"    : "Alerts fetched successfully",
            "farmer_id"  : farmer_id,
            "total"      : len(alerts),
            "unread_only": unread_only,
            "alerts"     : alerts
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Get all alerts route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch alerts"
        )


#  Get Alert Summary 
@router.get(
    "/summary",
    status_code=status.HTTP_200_OK,
    summary="Get alert summary for farmer dashboard"
)
async def alert_summary(
    current_user: dict = Depends(get_current_farmer)
):
    """
    Get alert summary counts for farmer dashboard.
    Returns total, unread, high/medium/low counts
    and latest unread alert for navbar badge.
    """
    try:
        farmer_id = str(current_user["_id"])
        summary   = await get_alert_summary(farmer_id)

        logger.info(f" Alert summary fetched for: {farmer_id}")

        return {
            "message" : "Alert summary fetched successfully",
            **summary
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Alert summary route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch alert summary"
        )


#  Get Unread Count 
@router.get(
    "/unread-count",
    status_code=status.HTTP_200_OK,
    summary="Get unread alert count for navbar badge"
)
async def unread_count(
    current_user: dict = Depends(get_current_farmer)
):
    """
    Get count of unread alerts for navbar notification badge.
    Lightweight endpoint  called frequently by frontend.
    """
    try:
        farmer_id = str(current_user["_id"])
        count     = await get_unread_count(farmer_id)

        return {
            "message"      : "Unread count fetched successfully",
            "unread_count" : count.get("unread_count", 0)
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Unread count route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch unread count"
        )


#  Mark Alert as Read 
@router.put(
    "/read/{alert_id}",
    status_code=status.HTTP_200_OK,
    summary="Mark a specific alert as read"
)
async def mark_read(
    alert_id     : str,
    current_user : dict = Depends(get_current_farmer)
):
    """
    Mark a specific alert as read by alert ID.
    Records the read timestamp in MongoDB.
    """
    try:
        farmer_id = str(current_user["_id"])

        result = await mark_alert_read(
            farmer_id = farmer_id,
            alert_id  = alert_id
        )

        logger.info(
            f" Alert marked as read: {alert_id} "
            f"by farmer: {farmer_id}"
        )

        return {
            "message"  : "Alert marked as read",
            "alert_id" : alert_id
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Mark read route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark alert as read"
        )


#  Mark All Alerts as Read 
@router.put(
    "/read-all",
    status_code=status.HTTP_200_OK,
    summary="Mark all alerts as read"
)
async def mark_all_read(
    current_user: dict = Depends(get_current_farmer)
):
    """
    Mark all unread alerts as read for current farmer.
    Used when farmer clicks 'Mark all as read' button.
    """
    try:
        farmer_id = str(current_user["_id"])
        result    = await mark_all_alerts_read(farmer_id)

        logger.info(
            f" All alerts marked as read "
            f"for farmer: {farmer_id}"
        )

        return {
            "message"      : "All alerts marked as read",
            "updated_count": result.get("updated_count", 0)
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Mark all read route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark all alerts as read"
        )


#  Delete Old Alerts 
@router.delete(
    "/cleanup",
    status_code=status.HTTP_200_OK,
    summary="Delete read alerts older than 30 days"
)
async def cleanup_alerts(
    current_user : dict = Depends(get_current_farmer),
    days         : int  = Query(default=30, ge=7, le=365)
):
    """
    Delete old read alerts to keep database clean.
    Only deletes alerts marked as read.
    Unread alerts are never deleted.
    """
    try:
        farmer_id = str(current_user["_id"])
        result    = await delete_old_alerts(
            farmer_id = farmer_id,
            days      = days
        )

        logger.info(
            f" Old alerts cleaned for farmer: {farmer_id} "
            f" deleted: {result.get('deleted_count', 0)}"
        )

        return {
            "message"      : f"Alerts older than {days} days deleted",
            "deleted_count": result.get("deleted_count", 0)
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Cleanup alerts route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cleanup alerts"
        )