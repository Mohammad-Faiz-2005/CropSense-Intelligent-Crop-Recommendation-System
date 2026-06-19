# 
# CropSense  Database Configuration
# Handles MongoDB Atlas connection, collections, and indexes
# 

from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import (
    ConnectionFailure,
    ServerSelectionTimeoutError,
    ConfigurationError,
    OperationFailure
)
from dotenv import load_dotenv
import os
import sys
import logging

#  Logger Setup 
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

#  Load Environment Variables 
load_dotenv()

MONGO_URL = os.getenv("MONGO_URL")

#  Validate Environment Variables 
if not MONGO_URL:
    logger.error(" MONGO_URL not found in .env file")
    sys.exit(1)

#  MongoDB Connection 
try:
    client = MongoClient(
        MONGO_URL,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=5000,
        socketTimeoutMS=5000,
        maxPoolSize=50,
        minPoolSize=5,
        retryWrites=True,
        retryReads=True
    )

    # Test connection
    client.admin.command("ping")
    logger.info(" MongoDB connected successfully")

except ConfigurationError as e:
    logger.error(f" MongoDB configuration error: {str(e)}")
    logger.error("Check your MONGO_URL format in .env file")
    sys.exit(1)

except ServerSelectionTimeoutError as e:
    logger.error(f" MongoDB server timeout: {str(e)}")
    logger.error("Check your internet connection or MongoDB Atlas status")
    sys.exit(1)

except ConnectionFailure as e:
    logger.error(f" MongoDB connection failed: {str(e)}")
    logger.error("Check your MongoDB Atlas username and password")
    sys.exit(1)

except Exception as e:
    logger.error(f" Unexpected database error: {str(e)}")
    sys.exit(1)

#  Database 
db = client["cropsense"]

#  Collections 
users_collection            = db["users"]
soil_tests_collection       = db["soil_tests"]
recommendations_collection  = db["recommendations"]
fertilizer_collection       = db["fertilizer"]
alerts_collection           = db["alerts"]
reports_collection          = db["reports"]
model_results_collection    = db["model_results"]

#  Create Indexes 
try:
    # Users  unique email index
    users_collection.create_index(
        [("email", ASCENDING)],
        unique=True,
        name="email_unique_index"
    )

    # Users  role index for admin queries
    users_collection.create_index(
        [("role", ASCENDING)],
        name="role_index"
    )

    # Soil tests  farmer query index
    soil_tests_collection.create_index(
        [("farmer_id", ASCENDING)],
        name="farmer_id_index"
    )

    # Soil tests  date sorting index
    soil_tests_collection.create_index(
        [("created_at", DESCENDING)],
        name="created_at_desc_index"
    )

    # Soil tests  compound index for farmer + date
    soil_tests_collection.create_index(
        [("farmer_id", ASCENDING), ("created_at", DESCENDING)],
        name="farmer_date_compound_index"
    )

    # Recommendations  soil test reference index
    recommendations_collection.create_index(
        [("soil_test_id", ASCENDING)],
        name="soil_test_id_index"
    )

    # Recommendations  farmer index
    recommendations_collection.create_index(
        [("farmer_id", ASCENDING)],
        name="rec_farmer_id_index"
    )

    # Alerts  farmer + read status index
    alerts_collection.create_index(
        [("farmer_id", ASCENDING), ("is_read", ASCENDING)],
        name="farmer_alert_index"
    )

    # Alerts  date index for sorting
    alerts_collection.create_index(
        [("created_at", DESCENDING)],
        name="alert_date_index"
    )

    # Reports  farmer index
    reports_collection.create_index(
        [("farmer_id", ASCENDING)],
        name="report_farmer_index"
    )

    # Reports  date index
    reports_collection.create_index(
        [("created_at", DESCENDING)],
        name="report_date_index"
    )

    # Model results  model type index
    model_results_collection.create_index(
        [("model_type", ASCENDING)],
        name="model_type_index"
    )

    logger.info(" Database indexes created successfully")

except OperationFailure as e:
    logger.warning(f" Index creation warning: {str(e)}")

except Exception as e:
    logger.warning(f" Unexpected index error: {str(e)}")


#  Helper Functions 
def check_db_connection() -> bool:
    """Check if MongoDB connection is alive"""
    try:
        client.admin.command("ping")
        return True
    except Exception as e:
        logger.error(f" DB connection check failed: {str(e)}")
        return False


def get_collection(name: str):
    """Dynamically get any collection by name"""
    try:
        return db[name]
    except Exception as e:
        logger.error(f" Failed to get collection {name}: {str(e)}")
        return None


def get_db_stats() -> dict:
    """Get database statistics for admin dashboard"""
    try:
        stats = db.command("dbStats")
        return {
            "collections": stats.get("collections", 0),
            "documents": stats.get("objects", 0),
            "storage_size": stats.get("storageSize", 0),
            "indexes": stats.get("indexes", 0)
        }
    except Exception as e:
        logger.error(f" Failed to get DB stats: {str(e)}")
        return {}


def close_db_connection():
    """Close MongoDB connection gracefully"""
    try:
        client.close()
        logger.info(" MongoDB connection closed")
    except Exception as e:
        logger.error(f" Failed to close DB connection: {str(e)}")