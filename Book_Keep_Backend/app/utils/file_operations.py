import os
from fastapi import HTTPException
from fastapi.responses import JSONResponse
from app.messages import message
from fastapi import status
from app.constants import FILE_TYPES  # Adjust this if necessary
from app.core.config import settings
import re


async def delete_invoice_media(invoice_created, invoice_type: str) -> bool:
    """
    Delete the media file (image or pdf) associated with an invoice.

    Args:
        invoice_created: The Invoice object containing media URLs.
        invoice_type (str): Type of the file (IMAGE or PDF).

    Returns:
        bool: True if file was deleted, False otherwise.

    Raises:
        HTTPException: 404 if file not found, 500 if deletion fails.
    """
    
    try:
        if invoice_type == FILE_TYPES.IMAGE:
            file_url = invoice_created.mediaUrl
        elif invoice_type == FILE_TYPES.PDF:
            file_url = invoice_created.fileUrl
        else:
            # raise HTTPException(status_code=400, detail="Invalid file type.")
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message.INVALID_FILE_FORMAT}
                )

        if not file_url:
            return False  # No file to delete

        file_path = os.path.join(settings.MEDIA_ROOT, file_url)

        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        else:
            # raise HTTPException(status_code=404, detail="File not found.")
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message.FILE_NOT_FOUND}
                )



    except HTTPException:
        raise  # Re-raise HTTP-specific exceptions untouched
    except Exception as e:
        # raise HTTPException(status_code=500, detail=f"Error deleting file: {str(e)}")
        return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message.ERROR_FILE_DELETION}
                )



import os

def clean_filename(filename: str) -> str:
    name_part, extension = filename.rsplit('.', 1)  
    print(name_part)
    if "_" in name_part:
        base_name = name_part.rsplit('_', 1)[0]  
        return base_name + '.'+extension 
    return filename  