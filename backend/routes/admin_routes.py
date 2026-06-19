# 
# CropSense  Admin Routes
# Handles admin dashboard, user management & system stats
# 

import logging
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, status, Depends, Query
from bson import ObjectId
from typing import Optional

from auth import get_current_admin
from database import (
    users_collection,
    soil_tests_collection,
    recommendations_collection,
    alerts_collection,
    reports_collection,
    model_results_collection,
    get_db_stats
)
from models import UpdateUserStatus

#  Logger Setup 
logger = logging.getLogger(__name__)

#  Router Setup 
router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"]
)


#  Get Dashboard Stats 
@router.get(
    "/stats",
    status_code=status.HTTP_200_OK,
    summary="Get complete admin dashboard statistics"
)
async def get_admin_stats(
    current_user: dict = Depends(get_current_admin)
):
    """
    Get complete system statistics for admin dashboard.
    Includes users, scans, alerts, reports & DB stats.
    """
    try:
        #  User Stats 
        total_users    = users_collection.count_documents({})
        total_farmers  = users_collection.count_documents({"role": "farmer"})
        total_admins   = users_collection.count_documents({"role": "admin"})
        blocked_users  = users_collection.count_documents({"is_blocked": True})

        #  Scan Stats 
        total_scans    = soil_tests_collection.count_documents({})
        today_start    = datetime.utcnow().replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        scans_today    = soil_tests_collection.count_documents({
            "created_at": {"$gte": today_start}
        })
        scans_this_week= soil_tests_collection.count_documents({
            "created_at": {"$gte": datetime.utcnow() - timedelta(days=7)}
        })

        #  Alert Stats 
        total_alerts   = alerts_collection.count_documents({})
        unread_alerts  = alerts_collection.count_documents({"is_read": False})

        #  Report Stats 
        total_reports  = reports_collection.count_documents({})

        #  Most Recommended Crop 
        pipeline = [
            {"$unwind": "$top_crops"},
            {"$group": {
                "_id"  : "$top_crops.crop",
                "count": {"$sum": 1}
            }},
            {"$sort" : {"count": -1}},
            {"$limit": 1}
        ]
        top_crop_data  = list(
            recommendations_collection.aggregate(pipeline)
        )
        most_recommended = (
            top_crop_data[0]["_id"]
            if top_crop_data else "N/A"
        )

        #  Average Soil Health 
        health_pipeline = [
            {"$group": {
                "_id"       : None,
                "avg_health": {"$avg": "$soil_health"}
            }}
        ]
        health_data  = list(
            soil_tests_collection.aggregate(health_pipeline)
        )
        avg_health   = round(
            health_data[0]["avg_health"]
            if health_data else 0, 2
        )

        #  DB Stats 
        db_stats = get_db_stats()

        logger.info(" Admin stats fetched successfully")

        return {
            "message"          : "Stats fetched successfully",
            "users"            : {
                "total"        : total_users,
                "farmers"      : total_farmers,
                "admins"       : total_admins,
                "blocked"      : blocked_users
            },
            "scans"            : {
                "total"        : total_scans,
                "today"        : scans_today,
                "this_week"    : scans_this_week,
                "avg_health"   : avg_health
            },
            "alerts"           : {
                "total"        : total_alerts,
                "unread"       : unread_alerts
            },
            "reports"          : {
                "total"        : total_reports
            },
            "most_recommended" : most_recommended,
            "db_stats"         : db_stats,
            "fetched_at"       : datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Admin stats error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch admin stats"
        )


#  Get All Users 
@router.get(
    "/users",
    status_code=status.HTTP_200_OK,
    summary="Get all registered users"
)
async def get_all_users(
    current_user : dict = Depends(get_current_admin),
    role         : Optional[str] = Query(default=None),
    is_blocked   : Optional[bool] = Query(default=None),
    limit        : int  = Query(default=20, ge=1, le=100),
    skip         : int  = Query(default=0,  ge=0)
):
    """
    Get paginated list of all users.
    Optional filters by role and blocked status.
    """
    try:
        #  Build Query 
        query = {}
        if role:
            query["role"]       = role
        if is_blocked is not None:
            query["is_blocked"] = is_blocked

        #  Fetch Users 
        users = list(
            users_collection.find(
                query,
                {"password": 0}  # Exclude password
            )
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )

        total = users_collection.count_documents(query)

        #  Format Response 
        formatted = []
        for user in users:
            formatted.append({
                "user_id"     : str(user["_id"]),
                "name"        : user.get("name",        ""),
                "email"       : user.get("email",       ""),
                "role"        : user.get("role",        ""),
                "language"    : user.get("language",    "en"),
                "location"    : user.get("location",    ""),
                "state"       : user.get("state",       ""),
                "is_blocked"  : user.get("is_blocked",  False),
                "total_scans" : user.get("total_scans", 0),
                "last_login"  : user.get("last_login",  None),
                "created_at"  : user.get(
                    "created_at",
                    datetime.utcnow()
                ).isoformat()
            })

        logger.info(f" Users fetched: {len(formatted)}")

        return {
            "message" : "Users fetched successfully",
            "total"   : total,
            "skip"    : skip,
            "limit"   : limit,
            "users"   : formatted
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Get all users error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch users"
        )


#  Get Single User 
@router.get(
    "/users/{user_id}",
    status_code=status.HTTP_200_OK,
    summary="Get single user details"
)
async def get_single_user(
    user_id      : str,
    current_user : dict = Depends(get_current_admin)
):
    """Get complete details of a single user including scan history"""
    try:
        #  Validate ObjectId 
        if not ObjectId.is_valid(user_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid user ID format"
            )

        #  Fetch User 
        user = users_collection.find_one(
            {"_id": ObjectId(user_id)},
            {"password": 0}
        )

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        #  Get User Scan Count 
        scan_count = soil_tests_collection.count_documents(
            {"farmer_id": user_id}
        )

        #  Get Latest Scan 
        latest_scan = soil_tests_collection.find_one(
            {"farmer_id": user_id},
            sort=[("created_at", -1)]
        )

        logger.info(f" Single user fetched: {user_id}")

        return {
            "message"     : "User fetched successfully",
            "user_id"     : str(user["_id"]),
            "name"        : user.get("name",       ""),
            "email"       : user.get("email",      ""),
            "role"        : user.get("role",       ""),
            "language"    : user.get("language",   "en"),
            "location"    : user.get("location",   ""),
            "state"       : user.get("state",      ""),
            "is_blocked"  : user.get("is_blocked", False),
            "total_scans" : scan_count,
            "last_login"  : user.get("last_login", None),
            "created_at"  : user.get(
                "created_at",
                datetime.utcnow()
            ).isoformat(),
            "latest_scan" : {
                "test_id"    : str(latest_scan["_id"])              if latest_scan else None,
                "location"   : latest_scan.get("location", "")     if latest_scan else None,
                "soil_health": latest_scan.get("soil_health", 0)   if latest_scan else None,
                "created_at" : latest_scan.get(
                    "created_at",
                    datetime.utcnow()
                ).isoformat()                                       if latest_scan else None
            }
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Get single user error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch user"
        )


#  Block / Unblock User 
@router.put(
    "/users/{user_id}/block",
    status_code=status.HTTP_200_OK,
    summary="Block or unblock a user"
)
async def block_unblock_user(
    user_id      : str,
    data         : UpdateUserStatus,
    current_user : dict = Depends(get_current_admin)
):
    """
    Block or unblock a user account.
    Blocked users cannot login or access any endpoints.
    Admin accounts cannot be blocked.
    """
    try:
        #  Validate ObjectId 
        if not ObjectId.is_valid(user_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid user ID format"
            )

        #  Prevent Self Block 
        if user_id == str(current_user["_id"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot block your own account"
            )

        #  Fetch User 
        user = users_collection.find_one({"_id": ObjectId(user_id)})

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        #  Prevent Admin Block 
        if user.get("role") == "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin accounts cannot be blocked"
            )

        #  Update Block Status 
        users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {
                "is_blocked" : data.is_blocked,
                "updated_at" : datetime.utcnow()
            }}
        )

        action = "blocked" if data.is_blocked else "unblocked"
        logger.info(f" User {action}: {user_id}")

        return {
            "message"    : f"User {action} successfully",
            "user_id"    : user_id,
            "is_blocked" : data.is_blocked
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Block/unblock user error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user status"
        )


#  Delete User 
@router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_200_OK,
    summary="Permanently delete a user account"
)
async def delete_user(
    user_id      : str,
    current_user : dict = Depends(get_current_admin)
):
    """
    Permanently delete a user and all their data.
    Deletes soil tests, recommendations, alerts & reports.
    Admin accounts cannot be deleted.
    """
    try:
        #  Validate ObjectId 
        if not ObjectId.is_valid(user_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid user ID format"
            )

        #  Prevent Self Delete 
        if user_id == str(current_user["_id"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot delete your own account"
            )

        #  Fetch User 
        user = users_collection.find_one({"_id": ObjectId(user_id)})

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        #  Prevent Admin Delete 
        if user.get("role") == "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin accounts cannot be deleted"
            )

        #  Delete All User Data 
        # Get all soil test IDs
        test_ids = [
            str(t["_id"])
            for t in soil_tests_collection.find(
                {"farmer_id": user_id}, {"_id": 1}
            )
        ]

        # Delete soil tests
        soil_result = soil_tests_collection.delete_many(
            {"farmer_id": user_id}
        )

        # Delete recommendations
        rec_result = recommendations_collection.delete_many(
            {"farmer_id": user_id}
        )

        # Delete alerts
        alert_result = alerts_collection.delete_many(
            {"farmer_id": user_id}
        )

        # Delete reports
        report_result = reports_collection.delete_many(
            {"farmer_id": user_id}
        )

        # Delete user
        users_collection.delete_one({"_id": ObjectId(user_id)})

        logger.info(f" User deleted: {user_id}")

        return {
            "message"              : "User deleted successfully",
            "user_id"              : user_id,
            "deleted_soil_tests"   : soil_result.deleted_count,
            "deleted_recommendations": rec_result.deleted_count,
            "deleted_alerts"       : alert_result.deleted_count,
            "deleted_reports"      : report_result.deleted_count
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Delete user error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete user"
        )


#  Get Scan Analytics 
@router.get(
    "/analytics/scans",
    status_code=status.HTTP_200_OK,
    summary="Get scan analytics for Chart.js dashboard"
)
async def get_scan_analytics(
    current_user : dict = Depends(get_current_admin),
    days         : int  = Query(default=7, ge=1, le=30)
):
    """
    Get daily scan counts for the last N days.
    Used to render Chart.js bar graph on admin dashboard.
    """
    try:
        labels = []
        counts = []

        for i in range(days - 1, -1, -1):
            day_start = datetime.utcnow().replace(
                hour=0, minute=0, second=0, microsecond=0
            ) - timedelta(days=i)
            day_end   = day_start + timedelta(days=1)

            count = soil_tests_collection.count_documents({
                "created_at": {
                    "$gte": day_start,
                    "$lt" : day_end
                }
            })

            labels.append(day_start.strftime("%d %b"))
            counts.append(count)

        logger.info(" Scan analytics fetched")

        return {
            "message": "Analytics fetched successfully",
            "labels" : labels,
            "counts" : counts,
            "days"   : days
        }

    except Exception as e:
        logger.error(f" Scan analytics error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch analytics"
        )


#  Get Model Comparison Results 
@router.get(
    "/models/comparison",
    status_code=status.HTTP_200_OK,
    summary="Get ML model comparison results"
)
async def get_model_comparison(
    current_user  : dict = Depends(get_current_admin),
    dataset_type  : str  = Query(default="crop")
):
    """
    Get ML model comparison results for model comparison page.
    Returns accuracy, precision, recall & F1 for all 7 models.
    """
    try:
        results = list(
            model_results_collection.find(
                {"dataset_type": dataset_type},
                {"_id": 0}
            )
            .sort("accuracy", -1)
        )

        if not results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No model comparison results found  run training first"
            )

        best_model = results[0] if results else {}

        logger.info(f" Model comparison fetched for: {dataset_type}")

        return {
            "message"      : "Model comparison fetched successfully",
            "dataset_type" : dataset_type,
            "models"       : results,
            "best_model"   : best_model.get("model_name", ""),
            "best_accuracy": best_model.get("accuracy",   0),
            "total_models" : len(results)
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Model comparison error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch model comparison"
        )