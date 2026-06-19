# 
# CropSense  FastAPI Main Application Entry Point
# Registers all routers, middleware & startup/shutdown events
# 

import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from dotenv import load_dotenv

from database import check_db_connection, close_db_connection
from routes.auth_routes    import router as auth_router
from routes.soil_routes    import router as soil_router
from routes.predict_routes import router as predict_router
from routes.weather_routes import router as weather_router
from routes.alert_routes   import router as alert_router
from routes.report_routes  import router as report_router
from routes.admin_routes   import router as admin_router

#  Load Environment Variables 
load_dotenv()

#  Logger Setup 
logging.basicConfig(
    level   = logging.INFO,
    format  = "%(asctime)s [%(levelname)s] %(name)s  %(message)s",
    handlers= [
        logging.StreamHandler(),
        logging.FileHandler("cropsense.log")
    ]
)
logger = logging.getLogger(__name__)

#  Environment Variables 
APP_NAME     = os.getenv("APP_NAME",    "CropSense")
APP_VERSION  = os.getenv("APP_VERSION", "1.0.0")
DEBUG        = os.getenv("DEBUG",       "False").lower() == "true"
FRONTEND_URL = os.getenv("FRONTEND_URL","http://localhost:3000")


#  Lifespan Events 
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup & shutdown events"""

    #  Startup 
    logger.info("=" * 60)
    logger.info(f"🌱 {APP_NAME} v{APP_VERSION} starting up...")
    logger.info("=" * 60)

    # Check DB connection
    if check_db_connection():
        logger.info(" Database connection verified")
    else:
        logger.error(" Database connection failed at startup")

    # Check ML models exist
    ml_dir = os.path.join(os.path.dirname(__file__), "ml_models")
    models = ["crop_model.pkl", "fertilizer_model.pkl", "scaler.pkl"]
    for model in models:
        path = os.path.join(ml_dir, model)
        if os.path.exists(path):
            logger.info(f" ML model found: {model}")
        else:
            logger.warning(f" ML model missing: {model}  run training first")

    # Check reports directory
    reports_dir = os.path.join(os.path.dirname(__file__), "reports")
    os.makedirs(reports_dir, exist_ok=True)
    logger.info(" Reports directory verified")

    logger.info(f" {APP_NAME} started successfully")
    logger.info(f"📡 API docs: http://localhost:8000/docs")
    logger.info("=" * 60)

    yield

    #  Shutdown 
    logger.info("=" * 60)
    logger.info(f"🛑 {APP_NAME} shutting down...")
    close_db_connection()
    logger.info(f" {APP_NAME} shutdown complete")
    logger.info("=" * 60)


#  FastAPI App 
app = FastAPI(
    title          = f"🌱 {APP_NAME} API",
    description    = """
## CropSense  AI Powered Crop Recommendation System

### Features
- 🌱 **Soil Analysis**  NPK & pH based crop prediction
- 🌤️ **Weather Integration**  Real-time weather via Open-Meteo API
- 🤖 **ML Models**  Random Forest & XGBoost predictions
- 🌾 **Crop Recommendation**  Top 5 crops with confidence scores
- 🧪 **Fertilizer Guide**  Type & quantity per acre
-  **Yield Estimation**  Min/avg/max yield prediction
- 🚨 **Weather Alerts**  7-day farming risk alerts
- 📄 **PDF Reports**  Multilingual (English, Hindi, Marathi)
- 👑 **Admin Panel**  User management & analytics

### Authentication
All endpoints (except register & login) require a **Bearer JWT token**.
Add `Authorization: Bearer <token>` to request headers.
    """,
    version        = APP_VERSION,
    docs_url       = "/docs",
    redoc_url      = "/redoc",
    openapi_url    = "/openapi.json",
    lifespan       = lifespan,
    debug          = DEBUG
)


#  CORS Middleware 
app.add_middleware(
    CORSMiddleware,
    allow_origins     = [
        FRONTEND_URL,
        "http://localhost:3000",
        "http://localhost:5173",
        "https://cropsense.vercel.app"
    ],
    allow_credentials = True,
    allow_methods     = ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers     = ["*"],
)


#  Trusted Host Middleware 
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts = ["*"]
)


#  Request Logging Middleware 
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests with response time"""
    start_time = datetime.utcnow()
    logger.info(
        f"📥 {request.method} {request.url.path} "
        f" Client: {request.client.host}"
    )

    response    = await call_next(request)
    end_time    = datetime.utcnow()
    duration_ms = (end_time - start_time).total_seconds() * 1000

    logger.info(
        f"📤 {request.method} {request.url.path} "
        f" Status: {response.status_code} "
        f" Duration: {duration_ms:.2f}ms"
    )

    return response


#  Global Exception Handlers 
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc    : RequestValidationError
):
    """Handle Pydantic validation errors with clear messages"""
    errors = []
    for error in exc.errors():
        errors.append({
            "field"  : " → ".join(str(e) for e in error["loc"]),
            "message": error["msg"],
            "type"   : error["type"]
        })

    logger.warning(f" Validation error: {errors}")

    return JSONResponse(
        status_code = status.HTTP_422_UNPROCESSABLE_ENTITY,
        content     = {
            "message": "Validation error  check your input data",
            "errors" : errors
        }
    )


@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc    : Exception
):
    """Handle all unhandled exceptions"""
    logger.error(f" Unhandled exception: {str(exc)}")

    return JSONResponse(
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
        content     = {
            "message": "Internal server error  please try again",
            "detail" : str(exc) if DEBUG else "Contact support"
        }
    )


#  Register All Routers 
app.include_router(auth_router)
app.include_router(soil_router)
app.include_router(predict_router)
app.include_router(weather_router)
app.include_router(alert_router)
app.include_router(report_router)
app.include_router(admin_router)


#  Root Endpoint 
@app.get(
    "/",
    tags    = ["Health"],
    summary = "Root endpoint  API health check"
)
async def root():
    """Check if API is running"""
    return {
        "app"       : APP_NAME,
        "version"   : APP_VERSION,
        "status"    : "running",
        "docs"      : "/docs",
        "message"   : "🌱 CropSense API is live",
        "timestamp" : datetime.utcnow().isoformat()
    }


#  Health Check Endpoint 
@app.get(
    "/health",
    tags    = ["Health"],
    summary = "Detailed health check"
)
async def health_check():
    """Detailed system health check for monitoring"""
    db_status  = check_db_connection()
    ml_dir     = os.path.join(os.path.dirname(__file__), "ml_models")

    crop_model = os.path.exists(
        os.path.join(ml_dir, "crop_model.pkl")
    )
    fert_model = os.path.exists(
        os.path.join(ml_dir, "fertilizer_model.pkl")
    )
    scaler     = os.path.exists(
        os.path.join(ml_dir, "scaler.pkl")
    )

    overall = all([db_status, crop_model, fert_model, scaler])

    return {
        "status"     : "healthy" if overall else "degraded",
        "app"        : APP_NAME,
        "version"    : APP_VERSION,
        "database"   : "connected"    if db_status  else "disconnected",
        "crop_model" : "loaded"       if crop_model else "missing",
        "fert_model" : "loaded"       if fert_model else "missing",
        "scaler"     : "loaded"       if scaler     else "missing",
        "timestamp"  : datetime.utcnow().isoformat()
    }


#  Run Application 
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host        = "0.0.0.0",
        port        = 8000,
        reload      = DEBUG,
        log_level   = "info",
        workers     = 1
    )