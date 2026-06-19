# 
# CropSense  Authentication Routes
# Handles register, login, logout & profile endpoints
# 

import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends
from bson import ObjectId

from database import users_collection
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    format_user_response
)
from models import (
    UserRegister,
    UserLogin,
    TokenResponse,
    UpdateLanguage
)

#  Logger Setup 
logger = logging.getLogger(__name__)

#  Router Setup 
router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


#  Register 
@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    summary="Register a new farmer or admin"
)
async def register(user: UserRegister):
    """
    Register a new user with name, email, password, role & location.
    Password is hashed using bcrypt before storing.
    """
    try:
        # Check if email already exists
        existing = users_collection.find_one({"email": user.email})
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered  please login"
            )

        # Hash password
        hashed_password = hash_password(user.password)

        # Build user document
        user_doc = {
            "name"          : user.name.strip(),
            "email"         : user.email.lower().strip(),
            "password"      : hashed_password,
            "role"          : user.role,
            "language"      : user.language,
            "location"      : user.location.strip(),
            "state"         : user.state.strip(),
            "is_blocked"    : False,
            "total_scans"   : 0,
            "created_at"    : datetime.utcnow(),
            "updated_at"    : datetime.utcnow(),
            "last_login"    : None
        }

        # Insert to MongoDB
        result  = users_collection.insert_one(user_doc)
        user_id = str(result.inserted_id)

        # Create JWT token
        token = create_access_token({
            "user_id" : user_id,
            "email"   : user.email,
            "role"    : user.role
        })

        logger.info(f" New user registered: {user.email}")

        return {
            "message"      : "Registration successful",
            "access_token" : token,
            "token_type"   : "bearer",
            "user"         : {
                "id"       : user_id,
                "name"     : user.name,
                "email"    : user.email,
                "role"     : user.role,
                "language" : user.language,
                "location" : user.location,
                "state"    : user.state
            }
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Registration error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed  please try again"
        )


#  Login 
@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    summary="Login with email & password"
)
async def login(user: UserLogin):
    """
    Login with email and password.
    Returns JWT token on success.
    """
    try:
        # Find user by email
        db_user = users_collection.find_one(
            {"email": user.email.lower().strip()}
        )

        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Check if blocked
        if db_user.get("is_blocked", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account blocked  contact admin"
            )

        # Verify password
        if not verify_password(user.password, db_user["password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Update last login
        users_collection.update_one(
            {"_id": db_user["_id"]},
            {"$set": {"last_login": datetime.utcnow()}}
        )

        # Create token
        user_id = str(db_user["_id"])
        token   = create_access_token({
            "user_id" : user_id,
            "email"   : db_user["email"],
            "role"    : db_user["role"]
        })

        logger.info(f" User logged in: {user.email}")

        return {
            "message"      : "Login successful",
            "access_token" : token,
            "token_type"   : "bearer",
            "user"         : format_user_response(db_user)
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Login error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed  please try again"
        )


#  Get Profile 
@router.get(
    "/profile",
    status_code=status.HTTP_200_OK,
    summary="Get current user profile"
)
async def get_profile(
    current_user: dict = Depends(get_current_user)
):
    """Get profile of currently logged in user"""
    try:
        return {
            "message" : "Profile fetched successfully",
            "user"    : format_user_response(current_user)
        }

    except Exception as e:
        logger.error(f" Get profile error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch profile"
        )


#  Update Language 
@router.put(
    "/language",
    status_code=status.HTTP_200_OK,
    summary="Update user language preference"
)
async def update_language(
    data         : UpdateLanguage,
    current_user : dict = Depends(get_current_user)
):
    """Update language preference for current user"""
    try:
        users_collection.update_one(
            {"_id": current_user["_id"]},
            {"$set": {
                "language"  : data.language,
                "updated_at": datetime.utcnow()
            }}
        )

        logger.info(f" Language updated: {data.language} for {current_user['email']}")

        return {
            "message" : "Language updated successfully",
            "language": data.language
        }

    except Exception as e:
        logger.error(f" Language update error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update language"
        )


#  Update Profile 
@router.put(
    "/profile",
    status_code=status.HTTP_200_OK,
    summary="Update user profile"
)
async def update_profile(
    data         : dict,
    current_user : dict = Depends(get_current_user)
):
    """Update name and location for current user"""
    try:
        allowed_fields = ["name", "location", "state"]
        update_data    = {
            k: v for k, v in data.items()
            if k in allowed_fields and v
        }

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No valid fields to update"
            )

        update_data["updated_at"] = datetime.utcnow()

        users_collection.update_one(
            {"_id": current_user["_id"]},
            {"$set": update_data}
        )

        logger.info(f" Profile updated for: {current_user['email']}")

        return {"message": "Profile updated successfully"}

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Profile update error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update profile"
        )


#  Change Password 
@router.put(
    "/change-password",
    status_code=status.HTTP_200_OK,
    summary="Change user password"
)
async def change_password(
    data         : dict,
    current_user : dict = Depends(get_current_user)
):
    """Change password for current user"""
    try:
        old_password = data.get("old_password", "")
        new_password = data.get("new_password", "")

        # Validate inputs
        if not old_password or not new_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Both old and new passwords are required"
            )

        if len(new_password) < 8:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password must be at least 8 characters"
            )

        # Verify old password
        if not verify_password(old_password, current_user["password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Old password is incorrect"
            )

        # Hash & update new password
        hashed = hash_password(new_password)
        users_collection.update_one(
            {"_id": current_user["_id"]},
            {"$set": {
                "password"  : hashed,
                "updated_at": datetime.utcnow()
            }}
        )

        logger.info(f" Password changed for: {current_user['email']}")
        return {"message": "Password changed successfully"}

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Change password error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to change password"
        )


#  Delete Account 
@router.delete(
    "/account",
    status_code=status.HTTP_200_OK,
    summary="Delete user account"
)
async def delete_account(
    data         : dict,
    current_user : dict = Depends(get_current_user)
):
    """Permanently delete user account"""
    try:
        password = data.get("password", "")

        # Verify password before deletion
        if not verify_password(password, current_user["password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect password"
            )

        # Delete user
        users_collection.delete_one({"_id": current_user["_id"]})

        logger.info(f" Account deleted: {current_user['email']}")
        return {"message": "Account deleted successfully"}

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Delete account error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete account"
        )