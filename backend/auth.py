# 
# CropSense  Authentication Module
# Handles JWT token creation, verification & password hashing
# 

from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime, timedelta
from dotenv import load_dotenv
from bson import ObjectId
import logging
import os

from database import users_collection

#  Logger Setup 
logger = logging.getLogger(__name__)

#  Load Environment Variables 
load_dotenv()

JWT_SECRET          = os.getenv("JWT_SECRET")
JWT_ALGORITHM       = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_MINUTES  = int(os.getenv("JWT_EXPIRE_MINUTES", 1440))

#  Validate Environment Variables 
if not JWT_SECRET:
    logger.error(" JWT_SECRET not found in .env file")
    raise RuntimeError("JWT_SECRET not configured")

if len(JWT_SECRET) < 32:
    logger.error(" JWT_SECRET too short  minimum 32 characters")
    raise RuntimeError("JWT_SECRET must be at least 32 characters")

#  Password Hashing 
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12
)

#  OAuth2 Scheme 
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


#  Password Functions 
def hash_password(password: str) -> str:
    """Hash a plain password using bcrypt"""
    try:
        return pwd_context.hash(password)
    except Exception as e:
        logger.error(f" Password hashing failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password processing failed"
        )

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify plain password against hashed password"""
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception as e:
        logger.error(f" Password verification failed: {str(e)}")
        return False


#  JWT Functions 
def create_access_token(data: dict) -> str:
    """Create JWT access token with expiry"""
    try:
        payload = data.copy()
        expire  = datetime.utcnow() + timedelta(minutes=JWT_EXPIRE_MINUTES)

        payload.update({
            "exp" : expire,
            "iat" : datetime.utcnow(),
            "iss" : "CropSense"
        })

        token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
        logger.info(f" Token created for user: {data.get('email')}")
        return token

    except Exception as e:
        logger.error(f" Token creation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token creation failed"
        )

def verify_access_token(token: str) -> dict:
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM]
        )
        return payload

    except jwt.ExpiredSignatureError:
        logger.warning(" Token expired")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired  please login again",
            headers={"WWW-Authenticate": "Bearer"}
        )

    except jwt.JWTClaimsError:
        logger.warning(" Invalid token claims")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token claims",
            headers={"WWW-Authenticate": "Bearer"}
        )

    except JWTError as e:
        logger.warning(f" JWT error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    except Exception as e:
        logger.error(f" Token verification error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token verification failed"
        )


#  Get Current User 
async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """Get current logged in user from JWT token"""
    try:
        # Verify token
        payload = verify_access_token(token)
        user_id = payload.get("user_id")

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
                headers={"WWW-Authenticate": "Bearer"}
            )

        # Get user from database
        user = users_collection.find_one({"_id": ObjectId(user_id)})

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"}
            )

        # Check if user is blocked
        if user.get("is_blocked", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your account has been blocked  contact admin"
            )

        return user

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Get current user failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication failed"
        )


#  Role Based Access 
async def get_current_farmer(
    current_user: dict = Depends(get_current_user)
) -> dict:
    """Verify current user is a farmer"""
    if current_user.get("role") != "farmer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied  farmers only"
        )
    return current_user

async def get_current_admin(
    current_user: dict = Depends(get_current_user)
) -> dict:
    """Verify current user is an admin"""
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied  admins only"
        )
    return current_user


#  Helper Functions 
def format_user_response(user: dict) -> dict:
    """Format user document for API response (remove password)"""
    try:
        return {
            "id"      : str(user["_id"]),
            "name"    : user.get("name", ""),
            "email"   : user.get("email", ""),
            "role"    : user.get("role", ""),
            "language": user.get("language", "en"),
            "location": user.get("location", ""),
            "state"   : user.get("state", "")
        }
    except Exception as e:
        logger.error(f" User formatting failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User data processing failed"
        )

def is_valid_object_id(id: str) -> bool:
    """Check if string is valid MongoDB ObjectId"""
    try:
        ObjectId(id)
        return True
    except Exception:
        return False