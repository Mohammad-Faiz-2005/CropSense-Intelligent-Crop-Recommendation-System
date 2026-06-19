# 
# CropSense  Prediction Routes
# Handles crop prediction, fertilizer & yield endpoints
# 

import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends, Query
from bson import ObjectId
from typing import Optional

from database import (
    soil_tests_collection,
    recommendations_collection,
    fertilizer_collection
)
from auth import get_current_farmer
from predict import (
    predict_crop,
    predict_fertilizer,
    predict_yield,
    calculate_soil_health
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/predict",
    tags=["Predictions"]
)


@router.post(
    "/crop/{test_id}",
    status_code=status.HTTP_200_OK,
    summary="Predict best crops for a soil test"
)
async def predict_crop_route(
    test_id      : str,
    current_user : dict = Depends(get_current_farmer),
    top_n        : int  = Query(default=5, ge=1, le=10)
):
    try:
        farmer_id = str(current_user["_id"])

        if not ObjectId.is_valid(test_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid test ID format"
            )

        soil_test = soil_tests_collection.find_one({"_id": ObjectId(test_id)})

        if not soil_test:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Soil test not found"
            )

        if soil_test.get("farmer_id") != farmer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied  not your soil test"
            )

        existing = recommendations_collection.find_one({"soil_test_id": test_id})

        if existing:
            return {
                "message"        : "Prediction fetched from cache",
                "test_id"        : test_id,
                "top_crops"      : existing.get("top_crops", []),
                "model_used"     : existing.get("model_used", ""),
                "model_accuracy" : existing.get("model_accuracy", 0),
                "prediction_time": existing.get("prediction_time", 0),
                "created_at"     : existing.get("created_at", datetime.utcnow()).isoformat()
            }

        result = await predict_crop(
            nitrogen    = soil_test.get("nitrogen",    0),
            phosphorus  = soil_test.get("phosphorus",  0),
            potassium   = soil_test.get("potassium",   0),
            pH          = soil_test.get("pH",          0),
            temperature = soil_test.get("temperature", 0),
            humidity    = soil_test.get("humidity",    0),
            rainfall    = soil_test.get("rainfall",    0),
            top_n       = top_n
        )

        rec_doc = {
            "farmer_id"      : farmer_id,
            "soil_test_id"   : test_id,
            "top_crops"      : result.get("top_crops", []),
            "model_used"     : result.get("model_used", ""),
            "model_accuracy" : result.get("model_accuracy", 0),
            "prediction_time": result.get("prediction_time", 0),
            "created_at"     : datetime.utcnow()
        }

        recommendations_collection.insert_one(rec_doc)

        return {
            "message"        : "Crop prediction successful",
            "test_id"        : test_id,
            "top_crops"      : result.get("top_crops", []),
            "model_used"     : result.get("model_used", ""),
            "model_accuracy" : result.get("model_accuracy", 0),
            "prediction_time": result.get("prediction_time", 0),
            "created_at"     : rec_doc["created_at"].isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f" Crop prediction route error: {str(e)}")
        raise HTTPException(status_code=500, detail="Crop prediction failed")


@router.post(
    "/fertilizer/{test_id}",
    status_code=status.HTTP_200_OK,
    summary="Predict fertilizer for selected crop"
)
async def predict_fertilizer_route(
    test_id      : str,
    data         : dict,
    current_user : dict = Depends(get_current_farmer)
):
    try:
        farmer_id  = str(current_user["_id"])
        crop_name  = data.get("crop_name", "")
        land_acres = data.get("land_acres", 1.0)

        if not crop_name:
            raise HTTPException(status_code=400, detail="crop_name is required")

        if not isinstance(land_acres, (int, float)) or land_acres <= 0:
            raise HTTPException(status_code=400, detail="land_acres must be a positive number")

        if not ObjectId.is_valid(test_id):
            raise HTTPException(status_code=422, detail="Invalid test ID format")

        soil_test = soil_tests_collection.find_one({"_id": ObjectId(test_id)})

        if not soil_test:
            raise HTTPException(status_code=404, detail="Soil test not found")

        if soil_test.get("farmer_id") != farmer_id:
            raise HTTPException(status_code=403, detail="Access denied  not your soil test")

        existing = fertilizer_collection.find_one({
            "soil_test_id": test_id,
            "crop"        : crop_name
        })

        if existing:
            return {
                "message"        : "Fertilizer data fetched from cache",
                "test_id"        : test_id,
                "crop"           : existing.get("crop"),
                "land_acres"     : existing.get("land_acres"),
                "fertilizer_type": existing.get("fertilizer_type"),
                "urea_kg"        : existing.get("urea_kg"),
                "dap_kg"         : existing.get("dap_kg"),
                "mop_kg"         : existing.get("mop_kg"),
                "total_kg"       : existing.get("total_kg"),
                "cost_estimate"  : existing.get("cost_estimate"),
                "apply_before"   : existing.get("apply_before"),
                "apply_after"    : existing.get("apply_after"),
                "organic_alt"    : existing.get("organic_alt"),
                "created_at"     : existing.get("created_at", datetime.utcnow()).isoformat()
            }

        #  8-feature schema: temperature, humidity, moisture, soil_type 
        result = await predict_fertilizer(
            nitrogen    = soil_test.get("nitrogen",   0),
            phosphorus  = soil_test.get("phosphorus", 0),
            potassium   = soil_test.get("potassium",  0),
            temperature = soil_test.get("temperature", 25),
            humidity    = soil_test.get("humidity",    60),
            moisture    = 40,
            soil_type   = "Loamy",
            crop_name   = crop_name,
            land_acres  = float(land_acres)
        )

        fert_doc = {
            "farmer_id"      : farmer_id,
            "soil_test_id"   : test_id,
            "crop"           : result.get("crop"),
            "land_acres"     : result.get("land_acres"),
            "fertilizer_type": result.get("fertilizer_type"),
            "urea_kg"        : result.get("urea_kg"),
            "dap_kg"         : result.get("dap_kg"),
            "mop_kg"         : result.get("mop_kg"),
            "total_kg"       : result.get("total_kg"),
            "cost_estimate"  : result.get("cost_estimate"),
            "apply_before"   : result.get("apply_before"),
            "apply_after"    : result.get("apply_after"),
            "organic_alt"    : result.get("organic_alt"),
            "created_at"     : datetime.utcnow()
        }

        fertilizer_collection.insert_one(fert_doc)

        return {
            "message"   : "Fertilizer prediction successful",
            "test_id"   : test_id,
            **result,
            "created_at": fert_doc["created_at"].isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f" Fertilizer prediction route error: {str(e)}")
        raise HTTPException(status_code=500, detail="Fertilizer prediction failed")


@router.post(
    "/yield/{test_id}",
    status_code=status.HTTP_200_OK,
    summary="Predict crop yield estimate"
)
async def predict_yield_route(
    test_id      : str,
    data         : dict,
    current_user : dict = Depends(get_current_farmer)
):
    try:
        farmer_id  = str(current_user["_id"])
        crop_name  = data.get("crop_name", "")
        land_acres = data.get("land_acres", 1.0)

        if not crop_name:
            raise HTTPException(status_code=400, detail="crop_name is required")

        if not ObjectId.is_valid(test_id):
            raise HTTPException(status_code=422, detail="Invalid test ID format")

        soil_test = soil_tests_collection.find_one({"_id": ObjectId(test_id)})

        if not soil_test:
            raise HTTPException(status_code=404, detail="Soil test not found")

        if soil_test.get("farmer_id") != farmer_id:
            raise HTTPException(status_code=403, detail="Access denied  not your soil test")

        result = await predict_yield(
            crop_name   = crop_name,
            land_acres  = float(land_acres),
            soil_health = soil_test.get("soil_health", 50)
        )

        return {
            "message"   : "Yield prediction successful",
            "test_id"   : test_id,
            **result,
            "created_at": datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f" Yield prediction route error: {str(e)}")
        raise HTTPException(status_code=500, detail="Yield prediction failed")


@router.get(
    "/summary/{test_id}",
    status_code=status.HTTP_200_OK,
    summary="Get full prediction summary for a soil test"
)
async def get_prediction_summary(
    test_id      : str,
    current_user : dict = Depends(get_current_farmer)
):
    try:
        farmer_id = str(current_user["_id"])

        if not ObjectId.is_valid(test_id):
            raise HTTPException(status_code=422, detail="Invalid test ID format")

        soil_test      = soil_tests_collection.find_one({"_id": ObjectId(test_id)})
        recommendation = recommendations_collection.find_one({"soil_test_id": test_id})
        fertilizer     = fertilizer_collection.find_one({"soil_test_id": test_id})

        if not soil_test:
            raise HTTPException(status_code=404, detail="Soil test not found")

        if soil_test.get("farmer_id") != farmer_id:
            raise HTTPException(status_code=403, detail="Access denied  not your soil test")

        return {
            "message"       : "Summary fetched successfully",
            "test_id"       : test_id,
            "soil_data"     : {
                "nitrogen"   : soil_test.get("nitrogen"),
                "phosphorus" : soil_test.get("phosphorus"),
                "potassium"  : soil_test.get("potassium"),
                "pH"         : soil_test.get("pH"),
                "soil_health": soil_test.get("soil_health"),
                "location"   : soil_test.get("location"),
            },
            "weather_data"  : {
                "temperature": soil_test.get("temperature"),
                "humidity"   : soil_test.get("humidity"),
                "rainfall"   : soil_test.get("rainfall"),
                "description": soil_test.get("description"),
            },
            "crop_recommendations": recommendation.get("top_crops", []) if recommendation else [],
            "fertilizer_guide"    : {
                "fertilizer_type": fertilizer.get("fertilizer_type") if fertilizer else None,
                "urea_kg"        : fertilizer.get("urea_kg")         if fertilizer else None,
                "dap_kg"         : fertilizer.get("dap_kg")          if fertilizer else None,
                "mop_kg"         : fertilizer.get("mop_kg")          if fertilizer else None,
                "cost_estimate"  : fertilizer.get("cost_estimate")   if fertilizer else None,
            },
            "created_at"    : soil_test.get("created_at", datetime.utcnow()).isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f" Summary fetch error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch prediction summary")