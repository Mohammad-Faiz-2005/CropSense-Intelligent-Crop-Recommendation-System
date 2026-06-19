# 
# CropSense  ML Prediction Module
# Handles crop & fertilizer prediction using trained ML models
# 

#  Add this import near the top with the other model loads 
import pickle
import numpy as np
import logging
import time
import os
from fastapi import HTTPException, status
from datetime import datetime
from typing import Optional

#  Logger Setup 
logger = logging.getLogger(__name__)

#  Model Paths 
BASE_DIR             = os.path.dirname(os.path.abspath(__file__))
ML_DIR               = os.path.join(BASE_DIR, "ml_models")
CROP_MODEL_PATH      = os.path.join(ML_DIR, "crop_model.pkl")
FERTILIZER_MODEL_PATH= os.path.join(ML_DIR, "fertilizer_model.pkl")
SCALER_PATH          = os.path.join(ML_DIR, "scaler.pkl")
FERTILIZER_ENCODER_PATH = os.path.join(
    ML_DIR,
    "fertilizer_encoder.pkl"
)

#  Crop Information Database 
CROP_INFO = {
    "rice"       : {"season": "Kharif",  "water": "High",   "days": 120, "profit": "₹25,000-35,000/acre"},
    "maize"      : {"season": "Kharif",  "water": "Medium", "days": 90,  "profit": "₹18,000-25,000/acre"},
    "chickpea"   : {"season": "Rabi",    "water": "Low",    "days": 100, "profit": "₹20,000-28,000/acre"},
    "kidneybeans": {"season": "Kharif",  "water": "Medium", "days": 90,  "profit": "₹22,000-30,000/acre"},
    "pigeonpeas" : {"season": "Kharif",  "water": "Low",    "days": 150, "profit": "₹18,000-24,000/acre"},
    "mothbeans"  : {"season": "Kharif",  "water": "Low",    "days": 75,  "profit": "₹15,000-20,000/acre"},
    "mungbean"   : {"season": "Kharif",  "water": "Low",    "days": 65,  "profit": "₹16,000-22,000/acre"},
    "blackgram"  : {"season": "Kharif",  "water": "Low",    "days": 70,  "profit": "₹18,000-24,000/acre"},
    "lentil"     : {"season": "Rabi",    "water": "Low",    "days": 110, "profit": "₹20,000-28,000/acre"},
    "pomegranate": {"season": "Annual",  "water": "Medium", "days": 180, "profit": "₹80,000-120,000/acre"},
    "banana"     : {"season": "Annual",  "water": "High",   "days": 300, "profit": "₹60,000-90,000/acre"},
    "mango"      : {"season": "Summer",  "water": "Medium", "days": 365, "profit": "₹50,000-80,000/acre"},
    "grapes"     : {"season": "Winter",  "water": "Medium", "days": 180, "profit": "₹70,000-100,000/acre"},
    "watermelon" : {"season": "Summer",  "water": "Medium", "days": 80,  "profit": "₹25,000-40,000/acre"},
    "muskmelon"  : {"season": "Summer",  "water": "Medium", "days": 75,  "profit": "₹22,000-35,000/acre"},
    "apple"      : {"season": "Winter",  "water": "Medium", "days": 365, "profit": "₹100,000-150,000/acre"},
    "orange"     : {"season": "Winter",  "water": "Medium", "days": 365, "profit": "₹60,000-90,000/acre"},
    "papaya"     : {"season": "Annual",  "water": "Medium", "days": 240, "profit": "₹40,000-60,000/acre"},
    "coconut"    : {"season": "Annual",  "water": "High",   "days": 365, "profit": "₹30,000-50,000/acre"},
    "cotton"     : {"season": "Kharif",  "water": "Medium", "days": 180, "profit": "₹25,000-40,000/acre"},
    "jute"       : {"season": "Kharif",  "water": "High",   "days": 120, "profit": "₹15,000-22,000/acre"},
    "coffee"     : {"season": "Annual",  "water": "High",   "days": 365, "profit": "₹80,000-120,000/acre"},
}

#  Fertilizer Information 
FERTILIZER_INFO = {
    "Urea"              : {"N": 46, "P": 0,  "K": 0,  "cost_per_kg": 6},
    "DAP"               : {"N": 18, "P": 46, "K": 0,  "cost_per_kg": 27},
    "MOP"               : {"N": 0,  "P": 0,  "K": 60, "cost_per_kg": 17},
    "NPK 17-17-17"      : {"N": 17, "P": 17, "K": 17, "cost_per_kg": 25},
    "SSP"               : {"N": 0,  "P": 16, "K": 0,  "cost_per_kg": 10},
    "Ammonium Sulphate" : {"N": 21, "P": 0,  "K": 0,  "cost_per_kg": 12},
    "Organic Compost"   : {"N": 2,  "P": 1,  "K": 2,  "cost_per_kg": 4},
}

#  Load ML Models 
def load_model(path: str, model_name: str):
    """Load a pickle model from disk"""
    try:
        if not os.path.exists(path):
            logger.error(f" Model file not found: {path}")
            raise FileNotFoundError(f"{model_name} not found at {path}")

        with open(path, "rb") as f:
            model = pickle.load(f)

        logger.info(f" {model_name} loaded successfully")
        return model

    except FileNotFoundError as e:
        logger.error(f" {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"{model_name} not available  please train models first"
        )

    except Exception as e:
        logger.error(f" Failed to load {model_name}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to load {model_name}"
        )

#  Load Models at Startup 
try:
    crop_model = load_model(
        CROP_MODEL_PATH,
        "Crop Model"
    )

    fertilizer_model = load_model(
        FERTILIZER_MODEL_PATH,
        "Fertilizer Model"
    )

    scaler = load_model(
        SCALER_PATH,
        "Scaler"
    )

    fertilizer_encoders = load_model(
        FERTILIZER_ENCODER_PATH,
        "Fertilizer Encoders"
    )

    logger.info(" All ML models loaded successfully")

except Exception as e:
    logger.error(f" Model loading failed: {str(e)}")

    crop_model = None
    fertilizer_model = None
    scaler = None
    fertilizer_encoders = None


#  Validate Inputs 
def validate_soil_inputs(
    nitrogen   : float,
    phosphorus : float,
    potassium  : float,
    pH         : float,
    temperature: float,
    humidity   : float,
    rainfall   : float
) -> bool:
    """Validate all soil and weather inputs are in valid range"""
    validations = [
        (0   <= nitrogen    <= 140, "Nitrogen must be between 0-140 mg/kg"),
        (0   <= phosphorus  <= 145, "Phosphorus must be between 0-145 mg/kg"),
        (0   <= potassium   <= 205, "Potassium must be between 0-205 mg/kg"),
        (0   <= pH          <= 14,  "pH must be between 0-14"),
        (-10 <= temperature <= 55,  "Temperature must be between -10 to 55°C"),
        (0   <= humidity    <= 100, "Humidity must be between 0-100%"),
        (0   <= rainfall    <= 5000,"Rainfall must be between 0-5000mm"),
    ]

    for is_valid, message in validations:
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=message
            )
    return True


#  Crop Prediction 
async def predict_crop(
    nitrogen    : float,
    phosphorus  : float,
    potassium   : float,
    pH          : float,
    temperature : float,
    humidity    : float,
    rainfall    : float,
    top_n       : int = 5
) -> dict:
    """Predict top N suitable crops based on soil & weather data"""
    try:
        # Check model loaded
        if crop_model is None or scaler is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Crop model not available  please train models first"
            )

        # Validate inputs
        validate_soil_inputs(
            nitrogen, phosphorus, potassium,
            pH, temperature, humidity, rainfall
        )

        # Prepare features
        features = np.array([[
            nitrogen, phosphorus, potassium,
            temperature, humidity, pH, rainfall
        ]])

        # Scale features
        features_scaled = scaler.transform(features)

        # Start timer
        start_time = time.time()

        # Get predictions & probabilities
        probabilities  = crop_model.predict_proba(features_scaled)[0]
        classes        = crop_model.classes_
        prediction_time= round(time.time() - start_time, 4)

        # Sort by confidence
        sorted_indices = np.argsort(probabilities)[::-1]
        top_crops      = []

        for i in range(min(top_n, len(classes))):
            idx        = sorted_indices[i]
            crop_name  = classes[idx].lower()
            confidence = round(float(probabilities[idx]) * 100, 2)
            crop_data  = CROP_INFO.get(crop_name, {
                "season": "Unknown",
                "water" : "Medium",
                "days"  : 90,
                "profit": "N/A"
            })

            top_crops.append({
                "crop"       : crop_name.capitalize(),
                "confidence" : confidence,
                "season"     : crop_data["season"],
                "water_need" : crop_data["water"],
                "growth_days": crop_data["days"],
                "profit"     : crop_data["profit"]
            })

        logger.info(f" Crop prediction complete  Top: {top_crops[0]['crop']}")

        return {
            "top_crops"      : top_crops,
            "model_used"     : type(crop_model).__name__,
            "prediction_time": prediction_time,
            "created_at"     : datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Crop prediction error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Crop prediction failed"
        )


#  Fertilizer Prediction 

#  Replace predict_fertilizer() entirely with this version 
async def predict_fertilizer(
    nitrogen   : float,
    phosphorus : float,
    potassium  : float,
    temperature: float,
    humidity   : float,
    moisture   : float,
    soil_type  : str,
    crop_name  : str,
    land_acres : float = 1.0
) -> dict:
    """Predict fertilizer recommendation  matches train_fertilizer.py's 8-feature schema"""
    try:
        if fertilizer_model is None or fertilizer_encoders is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Fertilizer model or encoders not available"
            )

        if land_acres <= 0 or land_acres > 1000:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Land size must be between 0.1 and 1000 acres"
            )

        #  Encode categorical fields using SAME encoders from training 
        soil_encoder = fertilizer_encoders.get("soil_type")
        crop_encoder = fertilizer_encoders.get("crop_type")

        try:
            soil_encoded = soil_encoder.transform([soil_type])[0] if soil_encoder else 0
            crop_encoded = crop_encoder.transform([crop_name])[0] if crop_encoder else 0
        except ValueError:
            # Unseen label during training  fallback instead of crashing
            soil_encoded = 0
            crop_encoded = 0

        #  Build 8-feature vector in EXACT training column order 
        # Order: Temperature, Humidity, Moisture, Soil Type, Crop Type, Nitrogen, Potassium, Phosphorous
        features = np.array([[
            temperature, humidity, moisture,
            soil_encoded, crop_encoded,
            nitrogen, potassium, phosphorus
        ]])

        fertilizer_encoded = fertilizer_model.predict(features)[0]

        target_encoder  = fertilizer_encoders.get("fertilizer_name")
        fertilizer_type = (
            target_encoder.inverse_transform([fertilizer_encoded])[0]
            if target_encoder else str(fertilizer_encoded)
        )

        fertilizer_data = FERTILIZER_INFO.get(fertilizer_type, {})

        base_quantity = 50
        urea_kg = round(base_quantity * (1 - nitrogen/140)   * land_acres, 2)
        dap_kg  = round(base_quantity * (1 - phosphorus/145) * land_acres, 2)
        mop_kg  = round(base_quantity * (1 - potassium/205)  * land_acres, 2)

        cost_per_kg   = fertilizer_data.get("cost_per_kg", 15)
        total_kg      = urea_kg + dap_kg + mop_kg
        cost_estimate = round(total_kg * cost_per_kg, 2)

        return {
            "crop"           : crop_name,
            "land_acres"     : land_acres,
            "fertilizer_type": fertilizer_type,
            "urea_kg"        : urea_kg,
            "dap_kg"         : dap_kg,
            "mop_kg"         : mop_kg,
            "total_kg"       : total_kg,
            "cost_estimate"  : f"₹{cost_estimate}",
            "apply_before"   : "Apply Urea & DAP before sowing",
            "apply_after"    : "Apply MOP 30 days after sowing",
            "organic_alt"    : "Mix 2 tonnes compost per acre as alternative",
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f" Fertilizer prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail="Fertilizer prediction failed")


#  Yield Prediction 
async def predict_yield(
    crop_name   : str,
    land_acres  : float,
    soil_health : float
) -> dict:
    """Estimate crop yield based on crop type and soil health"""
    try:
        # Base yield data (quintals per acre)
        YIELD_DATA = {
            "rice"       : {"min": 15, "avg": 22, "max": 30},
            "maize"      : {"min": 12, "avg": 18, "max": 25},
            "chickpea"   : {"min": 6,  "avg": 10, "max": 14},
            "cotton"     : {"min": 8,  "avg": 12, "max": 18},
            "wheat"      : {"min": 15, "avg": 20, "max": 28},
            "sugarcane"  : {"min": 200,"avg": 300,"max": 400},
            "default"    : {"min": 8,  "avg": 12, "max": 18}
        }

        # Get yield data
        crop_lower = crop_name.lower()
        yield_data = YIELD_DATA.get(crop_lower, YIELD_DATA["default"])

        # Apply soil health factor (0-100)
        health_factor = soil_health / 100

        # Calculate yields
        min_yield  = round(yield_data["min"] * health_factor * land_acres, 2)
        avg_yield  = round(yield_data["avg"] * health_factor * land_acres, 2)
        max_yield  = round(yield_data["max"] * health_factor * land_acres, 2)

        # Get profit info
        crop_data  = CROP_INFO.get(crop_lower, {})
        profit     = crop_data.get("profit", "N/A")

        result = {
            "crop"          : crop_name,
            "land_acres"    : land_acres,
            "soil_health"   : soil_health,
            "min_yield_qtl" : min_yield,
            "avg_yield_qtl" : avg_yield,
            "max_yield_qtl" : max_yield,
            "profit_estimate": profit,
            "unit"          : "quintals/acre"
        }

        logger.info(f" Yield prediction complete for: {crop_name}")
        return result

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Yield prediction error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Yield prediction failed"
        )


#  Soil Health Score 
def calculate_soil_health(
    nitrogen   : float,
    phosphorus : float,
    potassium  : float,
    pH         : float
) -> float:
    """Calculate soil health score out of 100"""
    try:
        # Ideal ranges
        n_score  = min(nitrogen   / 80  * 100, 100)
        p_score  = min(phosphorus / 60  * 100, 100)
        k_score  = min(potassium  / 100 * 100, 100)

        # pH score (ideal: 6.0-7.5)
        if 6.0 <= pH <= 7.5:
            ph_score = 100
        elif 5.5 <= pH < 6.0 or 7.5 < pH <= 8.0:
            ph_score = 70
        elif 5.0 <= pH < 5.5 or 8.0 < pH <= 8.5:
            ph_score = 40
        else:
            ph_score = 20

        # Weighted average
        health_score = round(
            (n_score * 0.30) +
            (p_score * 0.25) +
            (k_score * 0.25) +
            (ph_score * 0.20),
            2
        )

        logger.info(f" Soil health score: {health_score}")
        return health_score

    except Exception as e:
        logger.error(f" Soil health calculation error: {str(e)}")
        return 50.0