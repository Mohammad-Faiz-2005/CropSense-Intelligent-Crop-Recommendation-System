# 
# CropSense  Pydantic Data Models
# Defines all request/response schemas for API validation
# 

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

#  Enums 

class UserRole(str, Enum):
    FARMER = "farmer"
    ADMIN  = "admin"

class Language(str, Enum):
    ENGLISH = "en"
    HINDI   = "hi"
    MARATHI = "mr"

class AlertSeverity(str, Enum):
    LOW    = "low"
    MEDIUM = "medium"
    HIGH   = "high"

class AlertType(str, Enum):
    HEAVY_RAIN   = "heavy_rain"
    COLD_WAVE    = "cold_wave"
    HIGH_HUMIDITY = "high_humidity"
    DROUGHT      = "drought"
    HEAT_WAVE    = "heat_wave"

#  User Models 

class UserRegister(BaseModel):
    """Schema for user registration"""
    name     : str      = Field(..., min_length=2,  max_length=50)
    email    : EmailStr = Field(...)
    password : str      = Field(..., min_length=8,  max_length=50)
    role     : UserRole = Field(default=UserRole.FARMER)
    language : Language = Field(default=Language.ENGLISH)
    location : str      = Field(..., min_length=2,  max_length=100)
    state    : str      = Field(..., min_length=2,  max_length=50)

    @validator("password")
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one number")
        return v

    @validator("name")
    def validate_name(cls, v):
        if not v.replace(" ", "").isalpha():
            raise ValueError("Name must contain only letters")
        return v.strip()

    class Config:
        json_schema_extra = {
            "example": {
                "name"    : "Ramesh Kumar",
                "email"   : "ramesh@gmail.com",
                "password": "Farmer@123",
                "role"    : "farmer",
                "language": "hi",
                "location": "Pune",
                "state"   : "Maharashtra"
            }
        }

class UserLogin(BaseModel):
    """Schema for user login"""
    email    : EmailStr = Field(...)
    password : str      = Field(..., min_length=8)

    class Config:
        json_schema_extra = {
            "example": {
                "email"   : "ramesh@gmail.com",
                "password": "Farmer@123"
            }
        }

class UserResponse(BaseModel):
    """Schema for user response (no password)"""
    id       : str
    name     : str
    email    : str
    role     : str
    language : str
    location : str
    state    : str

class TokenResponse(BaseModel):
    """Schema for JWT token response"""
    access_token : str
    token_type   : str = "bearer"
    user         : UserResponse

class UpdateLanguage(BaseModel):
    """Schema for updating language preference"""
    language : Language = Field(...)

#  Soil Test Models 

class SoilInput(BaseModel):
    """Schema for soil nutrient input"""
    nitrogen    : float = Field(..., ge=0, le=140,  description="Nitrogen (mg/kg)")
    phosphorus  : float = Field(..., ge=0, le=145,  description="Phosphorus (mg/kg)")
    potassium   : float = Field(..., ge=0, le=205,  description="Potassium (mg/kg)")
    pH          : float = Field(..., ge=0, le=14,   description="Soil pH (0-14)")
    location    : str   = Field(..., min_length=2,  description="City or village name")

    @validator("pH")
    def validate_pH(cls, v):
        if v < 0 or v > 14:
            raise ValueError("pH must be between 0 and 14")
        return round(v, 1)

    @validator("nitrogen", "phosphorus", "potassium")
    def validate_nutrients(cls, v):
        if v < 0:
            raise ValueError("Nutrient values cannot be negative")
        return round(v, 2)

    class Config:
        json_schema_extra = {
            "example": {
                "nitrogen"  : 80,
                "phosphorus": 40,
                "potassium" : 35,
                "pH"        : 6.5,
                "location"  : "Pune"
            }
        }

class SoilTestResponse(BaseModel):
    """Schema for soil test response"""
    test_id     : str
    farmer_id   : str
    nitrogen    : float
    phosphorus  : float
    potassium   : float
    pH          : float
    location    : str
    temperature : float
    humidity    : float
    rainfall    : float
    created_at  : datetime

#  Weather Models 

class WeatherData(BaseModel):
    """Schema for weather data"""
    location    : str
    temperature : float = Field(..., description="Temperature in Celsius")
    humidity    : float = Field(..., description="Relative humidity %")
    rainfall    : float = Field(..., description="Annual rainfall in mm")
    description : str
    feels_like  : float
    wind_speed  : float

class WeatherForecast(BaseModel):
    """Schema for 7-day weather forecast"""
    date        : str
    max_temp    : float
    min_temp    : float
    humidity    : float
    rainfall    : float
    description : str

#  Prediction Models 

class CropPrediction(BaseModel):
    """Schema for individual crop prediction"""
    crop        : str
    confidence  : float
    season      : str
    water_need  : str
    growth_days : int
    profit      : str

class CropPredictionResponse(BaseModel):
    """Schema for crop prediction response"""
    test_id          : str
    top_crops        : List[CropPrediction]
    model_used       : str
    model_accuracy   : float
    prediction_time  : float
    created_at       : datetime

class FertilizerPrediction(BaseModel):
    """Schema for fertilizer prediction"""
    crop            : str
    fertilizer_type : str
    urea_kg         : float
    dap_kg          : float
    mop_kg          : float
    cost_estimate   : float
    apply_before    : str
    apply_after     : str

#  Alert Models 

class AlertResponse(BaseModel):
    """Schema for weather alert"""
    alert_id    : str
    farmer_id   : str
    alert_type  : str
    severity    : str
    message     : str
    advice      : str
    is_read     : bool
    created_at  : datetime

class MarkAlertRead(BaseModel):
    """Schema for marking alert as read"""
    alert_id : str

#  Report Models 

class ReportRequest(BaseModel):
    """Schema for PDF report generation"""
    test_id  : str
    language : Language = Field(default=Language.ENGLISH)

class ReportResponse(BaseModel):
    """Schema for report response"""
    report_id   : str
    farmer_id   : str
    test_id     : str
    language    : str
    file_path   : str
    created_at  : datetime

#  ML Model Comparison Models 

class ModelMetrics(BaseModel):
    """Schema for individual ML model metrics"""
    model_name  : str
    accuracy    : float
    precision   : float
    recall      : float
    f1_score    : float
    train_time  : float
    is_best     : bool = False

class ModelComparisonResponse(BaseModel):
    """Schema for model comparison response"""
    dataset_type  : str
    models        : List[ModelMetrics]
    best_model    : str
    best_accuracy : float
    created_at    : datetime

#  Admin Models 

class AdminStats(BaseModel):
    """Schema for admin dashboard statistics"""
    total_users         : int
    total_farmers       : int
    total_scans         : int
    total_scans_today   : int
    total_alerts        : int
    total_reports       : int
    most_recommended    : str
    db_stats            : dict

class UpdateUserStatus(BaseModel):
    """Schema for blocking/unblocking users"""
    user_id    : str
    is_blocked : bool