# 
# CropSense  Report Routes
# Handles PDF report generation & download endpoints
# 

import logging
import os
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends, Query
from fastapi.responses import FileResponse
from bson import ObjectId

from auth import get_current_farmer
from pdf_generator import generate_report
from models import ReportRequest
from database import reports_collection, soil_tests_collection

#  Logger Setup 
logger = logging.getLogger(__name__)

#  Router Setup 
router = APIRouter(
    prefix="/api/report",
    tags=["Reports"]
)


#  Generate Report 
@router.post(
    "/generate",
    status_code=status.HTTP_201_CREATED,
    summary="Generate PDF report for a soil test"
)
async def generate_pdf_report(
    data         : ReportRequest,
    current_user : dict = Depends(get_current_farmer)
):
    """
    Generate a professional multilingual PDF report.
    Supports English, Hindi & Marathi languages.
    Includes soil data, weather, crop recommendations
    fertilizer guide & yield estimate.
    Saves report metadata to MongoDB.
    """
    try:
        farmer_id = str(current_user["_id"])
        test_id   = data.test_id
        language  = data.language

        #  Validate ObjectId 
        if not ObjectId.is_valid(test_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid test ID format"
            )

        #  Check Ownership 
        soil_test = soil_tests_collection.find_one(
            {"_id": ObjectId(test_id)}
        )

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

        #  Generate PDF 
        filepath = await generate_report(
            farmer_id = farmer_id,
            test_id   = test_id,
            language  = language
        )

        #  Get Report from MongoDB 
        report = reports_collection.find_one(
            {"farmer_id": farmer_id, "test_id": test_id},
            sort=[("created_at", -1)]
        )

        report_id = str(report["_id"]) if report else None

        logger.info(
            f" Report generated: {report_id} "
            f"for farmer: {farmer_id}"
        )

        return {
            "message"   : "Report generated successfully",
            "report_id" : report_id,
            "farmer_id" : farmer_id,
            "test_id"   : test_id,
            "language"  : language,
            "file_path" : filepath,
            "created_at": datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Generate report route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate report"
        )


#  Download Report 
@router.get(
    "/download/{report_id}",
    status_code=status.HTTP_200_OK,
    summary="Download a generated PDF report"
)
async def download_report(
    report_id    : str,
    current_user : dict = Depends(get_current_farmer)
):
    """
    Download a previously generated PDF report by report ID.
    Returns the PDF file as a downloadable response.
    Verifies farmer ownership before allowing download.
    """
    try:
        farmer_id = str(current_user["_id"])

        #  Validate ObjectId 
        if not ObjectId.is_valid(report_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid report ID format"
            )

        #  Fetch Report from MongoDB 
        report = reports_collection.find_one(
            {"_id": ObjectId(report_id)}
        )

        if not report:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found"
            )

        #  Check Ownership 
        if report.get("farmer_id") != farmer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied  not your report"
            )

        #  Check File Exists 
        filepath = report.get("file_path", "")
        if not os.path.exists(filepath):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report file not found  please regenerate"
            )

        #  Return File Response 
        filename = report.get("filename", "cropsense_report.pdf")

        logger.info(
            f" Report downloaded: {report_id} "
            f"by farmer: {farmer_id}"
        )

        return FileResponse(
            path             = filepath,
            media_type       = "application/pdf",
            filename         = filename,
            headers          = {
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Download report route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to download report"
        )


#  Get Report History 
@router.get(
    "/history",
    status_code=status.HTTP_200_OK,
    summary="Get all generated reports for current farmer"
)
async def get_report_history(
    current_user : dict = Depends(get_current_farmer),
    limit        : int  = Query(default=10, ge=1, le=50)
):
    """
    Get list of all previously generated reports.
    Returns report metadata  not the actual PDF files.
    """
    try:
        farmer_id = str(current_user["_id"])

        #  Fetch Reports from MongoDB 
        reports = list(
            reports_collection.find({"farmer_id": farmer_id})
            .sort("created_at", -1)
            .limit(limit)
        )

        #  Format Response 
        formatted = []
        for report in reports:
            formatted.append({
                "report_id" : str(report["_id"]),
                "test_id"   : report.get("test_id",   ""),
                "language"  : report.get("language",  "en"),
                "filename"  : report.get("filename",  ""),
                "created_at": report.get(
                    "created_at",
                    datetime.utcnow()
                ).isoformat()
            })

        logger.info(
            f" Report history fetched: "
            f"{len(formatted)} reports for {farmer_id}"
        )

        return {
            "message" : "Report history fetched successfully",
            "total"   : len(formatted),
            "reports" : formatted
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Report history route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch report history"
        )


#  Delete Report 
@router.delete(
    "/{report_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a generated report"
)
async def delete_report(
    report_id    : str,
    current_user : dict = Depends(get_current_farmer)
):
    """
    Delete a report from MongoDB & delete PDF file from disk.
    Verifies ownership before deletion.
    """
    try:
        farmer_id = str(current_user["_id"])

        #  Validate ObjectId 
        if not ObjectId.is_valid(report_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid report ID format"
            )

        #  Fetch Report 
        report = reports_collection.find_one(
            {"_id": ObjectId(report_id)}
        )

        if not report:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found"
            )

        #  Check Ownership 
        if report.get("farmer_id") != farmer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied  not your report"
            )

        #  Delete PDF File from Disk 
        filepath = report.get("file_path", "")
        if os.path.exists(filepath):
            os.remove(filepath)
            logger.info(f" PDF file deleted: {filepath}")

        #  Delete from MongoDB 
        reports_collection.delete_one({"_id": ObjectId(report_id)})

        logger.info(
            f" Report deleted: {report_id} "
            f"by farmer: {farmer_id}"
        )

        return {"message": "Report deleted successfully"}

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Delete report route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete report"
        )


#  Regenerate Report 
@router.post(
    "/regenerate/{test_id}",
    status_code=status.HTTP_201_CREATED,
    summary="Regenerate report in a different language"
)
async def regenerate_report(
    test_id      : str,
    data         : dict,
    current_user : dict = Depends(get_current_farmer)
):
    """
    Regenerate a report for an existing soil test
    in a different language (en, hi, mr).
    """
    try:
        farmer_id = str(current_user["_id"])
        language  = data.get("language", "en")

        #  Validate Language 
        if language not in ["en", "hi", "mr"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Language must be 'en', 'hi' or 'mr'"
            )

        #  Validate ObjectId 
        if not ObjectId.is_valid(test_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid test ID format"
            )

        #  Check Ownership 
        soil_test = soil_tests_collection.find_one(
            {"_id": ObjectId(test_id)}
        )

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

        #  Generate New Report 
        filepath = await generate_report(
            farmer_id = farmer_id,
            test_id   = test_id,
            language  = language
        )

        logger.info(
            f" Report regenerated in {language} "
            f"for test: {test_id}"
        )

        return {
            "message"   : f"Report regenerated in {language}",
            "test_id"   : test_id,
            "language"  : language,
            "file_path" : filepath,
            "created_at": datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f" Regenerate report route error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to regenerate report"
        )