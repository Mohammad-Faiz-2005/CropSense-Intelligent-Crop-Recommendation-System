# 
# CropSense  Soil Routes
# Handles soil input, history & soil health endpoints
# 

import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends, Query
from bson import ObjectId
from typing import Optional

from database import (
    soil_tests_collection,
    recommendations_collection,
    fertilizer_collection,
    users_collection
)
from auth import get_current_user, get_current_farmer
from models import SoilInput, SoilTestResponse
from weather import get_current_weather
from predict import calculate_soil_health

#  Logger Setup 
logger = logging.getLogger(__name__)

#  Router Setup 
router = APIRouter(
    prefix="/api/soil",
    tags=["Soil Tests"]
)


#  Submit Soil Test 
@router.post(
    "/input",
    status_code=status.HTTP_201_CREATED,
    summary="Submit new soil test with NPK & location"
)
async def submit_soil_test(
    soil         : SoilInput,
    current_user : dict = Depends(get_current_farmer)
):
    """
    Submit soil nutrient values & location.
    Automatically fetches weather data for location.
    Calculates soil health score.
    Saves complete soil test to MongoDB.
    """
    try:
        farmer_id = str(current_user["_id"])

        #  Fetch Weather Data 
        logger.info(f"Fetching weather for: {soil.location}")
        weather = await get_current_weather(soil.location)

        #  Calculate Soil Health Score 
        soil_health = calculate_soil_health(
            nitrogen   = soil.nitrogen,
            phosphorus = soil.phosphorus,
            potassium  = soil.potassium,
            pH         = soil.pH
        )

        #  Build Soil Test Document 
        soil_doc = {
            "farmer_id"   : farmer_id,
            "farmer_name" : current_user.get("name", ""),
            "location"    : weather.get("location", soil.location),
            "state"       : weather.get("state", ""),
            "country"     : weather.get("country", "India"),

            # Soil nutrients (manual input)
            "nitrogen"    : soil.nitrogen,
            "phosphorus"  : soil.phosphorus,
            "potassium"   : soil.potassium,
            "pH"          : soil.pH,

            # Weather data (auto fetched)
            "temperature" : weather.get("temperature", 0),
            "humidity"    : weather.get("humidity",    0),
            "rainfall"    : weather.get("rainfall",    0),
            "feels_like"  : weather.get("feels_like",  0),
            "wind_speed"  : weather.get("wind_speed",  0),
            "description" : weather.get("description", ""),

            # Calculated scores
            "soil_health" : soil_health,

            # Metadata
            "created_at"  : datetime.utcnow(),
            "updated_at"  : datetime.utcnow()
        }

        #  Save to MongoDB 
        result  = soil_tests_collection.insert_one(soil_doc)
        test_id = str(result.inserted_id)

        #  Update Farmer Scan Count 
        users_collection.update_one(
            {"_id": current_user["_id"]},
            {"$inc": {"total_scans": 1}}
        )

        logger.info(f" Soil test saved: {test_id} for farmer: {farmer_id}")

        return {
            "message"     : "Soil test submitted successfully",
            "test_id"     : test_id,
            "soil_health" : soil_health,
            "weather"     : {
                "location"   : weather.get("location"),
                "temperature": weather.get("temperature"),
                "humidity"   : weather.get("humidity"),
                "rainfall"   : weather.get("rainfall"),
                "description": weather.get("description")
            },
            "created_at"  : soil_doc["created_at"].isoformat()
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Soil test submission error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit soil test"
        )


#  Get Single Soil Test 
@router.get(
    "/{test_id}",
    status_code=status.HTTP_200_OK,
    summary="Get a single soil test by ID"
)
async def get_soil_test(
    test_id      : str,
    current_user : dict = Depends(get_current_user)
):
    """Get full details of a single soil test"""
    try:
        # Validate ObjectId
        if not ObjectId.is_valid(test_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid test ID format"
            )

        # Fetch from MongoDB
        test = soil_tests_collection.find_one({"_id": ObjectId(test_id)})

        if not test:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Soil test not found"
            )

        # Check ownership (farmer can only see own tests)
        farmer_id = str(current_user["_id"])
        role      = current_user.get("role", "farmer")

        if role == "farmer" and test.get("farmer_id") != farmer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied  not your soil test"
            )

        # Format response
        return {
            "message"    : "Soil test fetched successfully",
            "test_id"    : str(test["_id"]),
            "farmer_id"  : test.get("farmer_id"),
            "location"   : test.get("location"),
            "state"      : test.get("state"),
            "nitrogen"   : test.get("nitrogen"),
            "phosphorus" : test.get("phosphorus"),
            "potassium"  : test.get("potassium"),
            "pH"         : test.get("pH"),
            "temperature": test.get("temperature"),
            "humidity"   : test.get("humidity"),
            "rainfall"   : test.get("rainfall"),
            "description": test.get("description"),
            "soil_health": test.get("soil_health"),
            "created_at" : test.get("created_at", datetime.utcnow()).isoformat()
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Get soil test error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch soil test"
        )


#  Get Soil Test History 
@router.get(
    "/history/all",
    status_code=status.HTTP_200_OK,
    summary="Get all soil tests for current farmer"
)
async def get_soil_history(
    current_user : dict  = Depends(get_current_farmer),
    limit        : int   = Query(default=20, ge=1, le=100),
    skip         : int   = Query(default=0,  ge=0),
    location     : Optional[str] = Query(default=None)
):
    """
    Get paginated soil test history for current farmer.
    Optional filter by location.
    """
    try:
        farmer_id = str(current_user["_id"])

        # Build query
        query = {"farmer_id": farmer_id}
        if location:
            query["location"] = {"$regex": location, "$options": "i"}

        # Fetch from MongoDB with pagination
        tests = list(
            soil_tests_collection.find(query)
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )

        # Get total count
        total = soil_tests_collection.count_documents(query)

        # Format response
        formatted = []
        for test in tests:
            formatted.append({
                "test_id"    : str(test["_id"]),
                "location"   : test.get("location", ""),
                "nitrogen"   : test.get("nitrogen",   0),
                "phosphorus" : test.get("phosphorus", 0),
                "potassium"  : test.get("potassium",  0),
                "pH"         : test.get("pH",         0),
                "temperature": test.get("temperature",0),
                "humidity"   : test.get("humidity",   0),
                "rainfall"   : test.get("rainfall",   0),
                "soil_health": test.get("soil_health",0),
                "created_at" : test.get("created_at", datetime.utcnow()).isoformat()
            })

        logger.info(f" History fetched: {len(formatted)} tests for {farmer_id}")

        return {
            "message"   : "History fetched successfully",
            "total"     : total,
            "skip"      : skip,
            "limit"     : limit,
            "tests"     : formatted
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Get history error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch soil history"
        )


#  Get Soil Health Trend 
@router.get(
    "/trend/health",
    status_code=status.HTTP_200_OK,
    summary="Get soil health trend over time"
)
async def get_soil_health_trend(
    current_user : dict = Depends(get_current_farmer),
    limit        : int  = Query(default=10, ge=1, le=50)
):
    """
    Get soil health score trend for Chart.js line graph.
    Returns dates and scores for the last N tests.
    """
    try:
        farmer_id = str(current_user["_id"])

        tests = list(
            soil_tests_collection.find(
                {"farmer_id": farmer_id},
                {"soil_health": 1, "created_at": 1, "location": 1}
            )
            .sort("created_at", -1)
            .limit(limit)
        )

        # Reverse for chronological order
        tests.reverse()

        trend = {
            "labels" : [t.get("created_at", datetime.utcnow()).strftime("%d %b") for t in tests],
            "scores" : [t.get("soil_health", 0) for t in tests],
            "locations": [t.get("location", "") for t in tests]
        }

        logger.info(f" Trend data fetched for: {farmer_id}")
        return {
            "message": "Trend data fetched successfully",
            "trend"  : trend
        }

    except Exception as e:
        logger.error(f" Trend fetch error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch soil health trend"
        )


#  Get Soil Stats 
@router.get(
    "/stats/summary",
    status_code=status.HTTP_200_OK,
    summary="Get soil stats summary for dashboard"
)
async def get_soil_stats(
    current_user: dict = Depends(get_current_farmer)
):
    """Get soil statistics summary for farmer dashboard"""
    try:
        farmer_id = str(current_user["_id"])

        # Total scans
        total_scans = soil_tests_collection.count_documents(
            {"farmer_id": farmer_id}
        )

        # Latest test
        latest = soil_tests_collection.find_one(
            {"farmer_id": farmer_id},
            sort=[("created_at", -1)]
        )

        # Average soil health
        pipeline = [
            {"$match" : {"farmer_id": farmer_id}},
            {"$group" : {
                "_id"         : None,
                "avg_health"  : {"$avg": "$soil_health"},
                "avg_nitrogen": {"$avg": "$nitrogen"},
                "avg_phosphorus": {"$avg": "$phosphorus"},
                "avg_potassium" : {"$avg": "$potassium"}
            }}
        ]
        avg_data = list(soil_tests_collection.aggregate(pipeline))
        averages = avg_data[0] if avg_data else {}

        return {
            "message"        : "Stats fetched successfully",
            "total_scans"    : total_scans,
            "avg_soil_health": round(averages.get("avg_health",     0), 2),
            "avg_nitrogen"   : round(averages.get("avg_nitrogen",   0), 2),
            "avg_phosphorus" : round(averages.get("avg_phosphorus", 0), 2),
            "avg_potassium"  : round(averages.get("avg_potassium",  0), 2),
            "latest_test"    : {
                "test_id"    : str(latest["_id"])           if latest else None,
                "location"   : latest.get("location", "")  if latest else None,
                "soil_health": latest.get("soil_health", 0) if latest else None,
                "created_at" : latest.get("created_at", datetime.utcnow()).isoformat() if latest else None
            }
        }

    except Exception as e:
        logger.error(f" Stats fetch error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch soil stats"
        )


#  Delete Soil Test 
@router.delete(
    "/{test_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a soil test"
)
async def delete_soil_test(
    test_id      : str,
    current_user : dict = Depends(get_current_farmer)
):
    """Delete a soil test and its related recommendations"""
    try:
        if not ObjectId.is_valid(test_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid test ID format"
            )

        farmer_id = str(current_user["_id"])

        # Check ownership
        test = soil_tests_collection.find_one({"_id": ObjectId(test_id)})
        if not test:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Soil test not found"
            )

        if test.get("farmer_id") != farmer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied  not your soil test"
            )

        # Delete soil test
        soil_tests_collection.delete_one({"_id": ObjectId(test_id)})

        # Delete related recommendations
        recommendations_collection.delete_many({"soil_test_id": test_id})

        # Delete related fertilizer data
        fertilizer_collection.delete_many({"soil_test_id": test_id})

        # Update scan count
        users_collection.update_one(
            {"_id": current_user["_id"]},
            {"$inc": {"total_scans": -1}}
        )

        logger.info(f" Soil test deleted: {test_id}")
        return {"message": "Soil test deleted successfully"}

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Delete test error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete soil test"
        )