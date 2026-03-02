import enum 
from datetime import datetime, timedelta
ACCESS_TOKEN_EXPIRE_MINUTES = 30
class FILE_TYPES:
    IMAGE = "image"
    PDF = "pdf"
class FILE_TYPES: 
  IMAGE='image'
  PDF='pdf'


class REGEX_PATTERNS:
    patterns = {
        "gstin": r"(^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$)|(^[0-9]{2}[A-Z]{10}[1-9A-Z]Z[0-9A-Z]$)|(^[0-9]{4}[A-Z]{3}[0-9]{5}[A-Z]{3}$)",
        "email": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,}$",
        # "pan": r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$",
        "date":r"^(0[1-9]|[12][0-9]|3[01])/(0[1-9]|1[0-2])/\d{4}$",
    }
    message={
        "gstin":"Please enter a valid GSTIN number.",
        "email":"Please enter a valid email address.",
        "date":"Please enter the valid date in DD/MM/YYYY format."
    }

class REGEX_IGNORE_FIELDS:
   CONSIGNEE="consigneedetails"

class ERROR_IDS:
   DISPLAY_ERROR_ID=0

class REQUIRED_FIELDS:
    fields={
        "supplierdetails":["name", "email", "address"],
        "items":["description", "rate", "amount"],
        "charges":["total"],
    }

class VALUE_TYPE:
    STR="text"
    NUMBER="number"
    # DECIMAL="decimal"
    # BOOLEAN="bool"

class Ocrtype(enum.Enum):
    DocTr=1
    Surya=0
class Status(enum.Enum):
    Approved=1
    Pending=0
    Processing=2
    Error=3
    duplicate=4

    
access_time=timedelta(hours=12)
refresh_time=timedelta(days=1)
# refresh_remember_time=timedelta(days=14)
access_type=0
refresh_type=1
format_map = {
        'jpg': 'JPEG',
        'jpeg': 'JPEG',
        'png': 'PNG',
        'bmp': 'BMP',
        'gif': 'GIF',
        'tiff': 'TIFF',
        'webp': 'WEBP'
    }