import os
from PIL import Image
from surya.recognition import RecognitionPredictor
from surya.detection import DetectionPredictor
from app.core.config import settings
import aiohttp
import json
import requests
import asyncio
import os
from PIL import Image
from surya.recognition import RecognitionPredictor
from surya.detection import DetectionPredictor
from app.core.config import settings
from fastapi.concurrency import run_in_threadpool
from app.constants import FILE_TYPES
from doctr.io import DocumentFile
from doctr.models import ocr_predictor
from app.constants import Ocrtype

from app.utils.ocr_model import doctr_model

def sync_text_extraction(image_path: str,file_type:str, logger):
    if file_type==FILE_TYPES.IMAGE:
        print('in Surya')
        new_image_path = os.path.join(settings.MEDIA_ROOT, image_path)

        # print(new_image_path)
        image = Image.open(new_image_path)
        langs = ["en"]

        recognition_predictor = RecognitionPredictor()
        detection_predictor = DetectionPredictor()
        predictions = recognition_predictor([image], [langs], detection_predictor)

        ocr_results = []
        ocr_confidence_result = []

        for item_set in predictions:
            for data in item_set.text_lines:
                ocr_results_dict = {
                    "value": data.text,
                    "confidenceScore": data.confidence
                }
                ocr_results.append(data.text)
                ocr_confidence_result.append(ocr_results_dict)

        ocr_text = "\n".join(ocr_results)
        print(ocr_text)
        print("here")
        print(ocr_confidence_result)
        return ocr_text, ocr_confidence_result
      
    else:
      try:
          # print('in doctr')
          new_pdf_path = os.path.join(settings.MEDIA_ROOT, image_path)
          document = DocumentFile.from_pdf(new_pdf_path)
          # print("PDF loaded successfully")

          # result = ocr_predictor(pretrained=True)(document)
          result = doctr_model(document)
          # print("OCR result obtained")

          if not result.pages:
              # print("No pages in OCR result")
              return "", []

          extracted_data = []
          ocr_results = []

          for page_idx, page in enumerate(result.pages):
              for block in page.blocks:
                  for line in block.lines:
                      line_text = ' '.join([word.value for word in line.words])
                      avg_confidence = sum(word.confidence for word in line.words) / len(line.words)
                      extracted_data.append({
                          "value": line_text,
                          "confidenceScore": round(avg_confidence, 4)
                      })
                      ocr_results.append(line_text)

          ocr_text = "\n".join(ocr_results)
          # print("Returning final OCR output")
          return ocr_text, extracted_data

      except Exception as e:
          print(f"Exception in doctr OCR: {e}")
          logger.error(f"Exception in doctr OCR: {e}")
          return "", []


async def text_extraction(image_path: str,file_type:str, logger):
    """
    Async wrapper around sync OCR to use in FastAPI code safely.
    """
    print(image_path)
    # print(file_type)
    # print('In ocr')

    logger.info("In ocr")

    return  sync_text_extraction(image_path, file_type,logger)


from app.core.config import settings  # <-- importing your settings

def text_mapping(ocr_text: str) -> dict:
    url = settings.api_url
    headers = {
        'Authorization': f'Bearer {settings.api_key}',
        'Content-Type': 'application/json'
    }
    data = {
        'model': settings.model,
        'messages': [
            {
                "role": "user",
                "content": f"""
Here is the OCR result:

{ocr_text}

Objective:
  You are an AI assistant specializing in extracting structured information from OCR-extracted invoice text. Your task is to accurately identify and map specific invoice fields to their corresponding values, even when the text is unstructured, scattered, or contains inconsistencies.

  Instructions for Data Extraction:
  1. Extract Essential Fields
    Identify and extract values for the following fields from the invoice:

    Invoice Details: Invoice Number, Invoice Date

    Seller Details: Complete Address, GST Number

    Buyer Details: Complete Address, GST Number

    Items Purchased/Sold: Description, Quantity, Rate, Amount

    Bank Details: Account Holder Name, Bank Name, Account Number, IFSC, SWIFT Code

    Financial Details: Total Amount, Taxes Levied (Taxable Value, IGST Rate, IGST Amount, Total Tax Amount, Tax Amount in Words)

  2. Text Mapping & Handling Unstructured Data
    Invoices are highly variable. The extracted text may be unordered, split across multiple lines, or contain noise.
    
    The invoice number may not appear as a single phrase — parts of it may be scattered. For example, the company name could be "Ekonkar Consultancy Services" and the invoice number could be "ECS-3131", where "ECS" and "3131" may appear in different parts of the text.

    Use intelligent pattern matching, context, and proximity to ensure correct reconstruction of invoice numbers. Pay special attention to cases where:
    - Invoice numbers are in the format like "ECS-3131", "INV-2024-001", or "2024/INV/033"
    - Parts of the invoice number (like prefixes or suffixes) are separated but logically connected
    - Company acronyms might overlap with invoice prefixes (e.g., "ECS" from "Ekonkar Consultancy Services")
    
    Critical Fields Always Present: Invoice Number, Invoice Date, Buyer Details, and Seller Details ,Detail regarding Amount(amount,tax applicable,total amount) must be extracted and cannot be null.

    Context-Based Matching: Sometimes, key values (e.g., Invoice Number) might appear alongside words like "Inv No.", "Invoice #", "Bill No."—identify such variations.

    Field Relationships: Some values might be close to their labels, while others might require pattern-based extraction (e.g., dates in DD-MM-YYYY or YYYY/MM/DD formats).
    
    Tax Details:Make sure if we have CGST and SGST then IGST should be null whereas when we have IGST amount then we will not have CGST and SGST. Please confirm the total amount using the rate,unit/quantity and then add the tax . The total amount  should come out to be same.
    
    Proper Text mapping:Mapping of various text like email check appropriatly if its a valid email or not eg the email must have the following regex r'''^[\w.-]+@[\w.-]+\.[a-zA-Z]{2,4}$'''
  
    Item Unit:Map the unit which can from one of these (KG,PCS,PC) if neither of the Units is found set the unit as null
    Date Format:The invoice date fomrat must be a common format for all the invoices please follow this order (DD/MM/YYYY)

    Multi-Line Handling: If a value spans multiple lines (e.g., addresses or item descriptions), correctly concatenate related text.

  3. Return Data in JSON Format
    The extracted invoice details must be structured in a valid JSON format using key-value pairs.

  4. Handle Missing Information Gracefully
    If a field is missing or unclear, return null for that field (except required fields).
    If a field cannot be determined with confidence, mark it as "uncertain" instead of returning incorrect values.
  
  5.Double Check
    companyPan is only added once in the suppliersDetails only.No need to add it as a different value in the end.
    After Mapping the values with its particular key. Try Running the values that are left and not associated with any key with the keys that are left empty. This will ensure that no data is left that needs  to be extracted. 

  6.If companyPan is present and the GST number is incomplete or missing, construct the GST number by prepending the 2-digit state code to the PAN, followed by the standard GST suffix.

  7. If the total amount in words matches the numerical total amount, calculate the CGST and SGST amounts (or IGST amount) by subtracting the sum of all item totals from the invoice total.
    If CGST and SGST are applicable, divide the remaining amount equally between them.
    If IGST is applicable instead, assign the entire remaining amount to IGST.
    Note: CGST and IGST cannot coexist in a single invoice.



   
   8.Items
    AN invoice can have more than 1 items of purchase/sales . Therfore the items in the JSON output format is list that contains the dictionary of each items in the invoice . Please map each item carefully
   
   9.Intelligent GST Number Handling
    A valid GSTIN follows: [2-digit state code][10-character PAN][1 entity digit][A-Z][1 check digit]
    First 2 digits must match the state code from the state name.
    The PAN segment must match companyPan if provided.
    If GST number is malformed or missing but PAN and State are available, reconstruct using:
    stateCode + PAN + defaultEntityCode + Z + defaultCheckDigit (e.g., 29ABCDE1234F1Z1)
    Accept various input formats (slashes, dashes, spaces).






  10. **Output JSON Format**
    Return your response as a valid JSON object only, with no additional text
    confidence score can be between 0 and 1.keep it 0 where value is null.
  {{
  "invoices":[
    "invoiceDetails": {{
      "invoiceNo": {{ "value": null, "confidenceScore": 0 }},
      "ewayBillNo": {{ "value": null, "confidenceScore": 0 }},
      "date": {{ "value": null, "confidenceScore": 0 }},
      "ackNo": {{ "value": null, "confidenceScore": 0 }},
      "ackDate": {{ "value": null, "confidenceScore": 0 }},
      "modeOfPayment": {{ "value": null, "confidenceScore": 0 }}
    }},
    "supplierDetails": {{
      "name": {{ "value": null, "confidenceScore": 0 }},
      "address": {{ "value": null, "confidenceScore": 0 }},
      "contact": {{ "value": null, "confidenceScore": 0 }},
      "companyPan": {{ "value": null, "confidenceScore": 0 }},
      "gstin": {{ "value": null, "confidenceScore": 0 }},
      "stateName": {{ "value": null, "confidenceScore": 0 }},
      "code": {{ "value": null, "confidenceScore": 0 }},
      "email": {{ "value": null, "confidenceScore": 0 }},
      
    }},
    "buyerDetails": {{
      "name": {{ "value": null, "confidenceScore": 0 }},
      "address": {{ "value": null, "confidenceScore": 0 }},
      "gstin": {{ "value": null, "confidenceScore": 0 }},
      "stateName": {{ "value": null, "confidenceScore": 0 }},
      "code": {{ "value": null, "confidenceScore": 0 }}
    }},
    "consigneeDetails": {{
      "name": {{ "value": null, "confidenceScore": 0 }},
      "address": {{ "value": null, "confidenceScore": 0 }},
      "gstin": {{ "value": null, "confidenceScore": 0 }},
      "stateName": {{ "value": null, "confidenceScore": 0 }},
      "code": {{ "value": null, "confidenceScore": 0 }}
    }},
    "items": [
      {{
        "description": {{ "value": null, "confidenceScore": 0 }},
        "hsnCode": {{ "value": null, "confidenceScore": 0 }},
        "quantity": {{ "value": null, "confidenceScore": 0 }},
        "unit": {{ "value": null, "confidenceScore": 0 }},
        "rate": {{ "value": null, "confidenceScore": 0 }},
        "discount": {{ "value": null, "confidenceScore": 0 }},
        "amount": {{"value": null, "confidenceScore": 0 }}
      }}
    ],
    "charges": {{
      "subtotal": {{ "value": null, "confidenceScore": 0 }},
      "discount": {{ "value": null, "confidenceScore": 0 }},
      "shipping": {{ "value": null, "confidenceScore": 0 }},
      "total": {{ "value": null, "confidenceScore": 0 }}
    }},
    "taxDetails": {{
      "taxableValue": {{ "value": null, "confidenceScore": 0 }},
      "cgstRate": {{ "value": null, "confidenceScore": 0 }},
      "cgstAmount": {{ "value": null, "confidenceScore": 0 }},
      "sgstRate": {{ "value": null, "confidenceScore": 0 }},
      "sgstAmount": {{ "value": null, "confidenceScore": 0 }},
      "igstRate": {{"value": null, "confidenceScore": 0 }},
      "igstAmount": {{ "value": null, "confidenceScore": 0 }},
      "totalTaxAmount": {{ "value": null, "confidenceScore": 0 }},
      "taxAmountInWords": {{ "value": null, "confidenceScore": 0 }}
    }},
    "companyBankDetails": {{
      "accountHolderName": {{ "value": null, "confidenceScore": 0 }},
      "bankName": {{ "value": null, "confidenceScore": 0 }},
      "accountNo": {{ "value": null, "confidenceScore": 0 }},
      "branchIfsc": {{ "value": null, "confidenceScore": 0 }},
      "swiftCode": {{ "value": null, "confidenceScore": 0 }}
    }}
    ]
  }}



        """    }
        ],
        "response_format": {"type": "json_object"}
    }

    response = requests.post(url, headers=headers, json=data)
    
    
    if response.status_code != 200:
        raise Exception(f"Failed to map text: {response.status_code} {response.text}")
    
    response_data = response.json()
    mapped_text = response_data["choices"][0]["message"]["content"]
    parsed_data = json.loads(mapped_text)
    return parsed_data

from typing import Any, List, Dict

def update_confidence_scores(data: Any, confidence_list: List[Dict[str, Any]]) -> Any:
    """
    Updates the confidence scores in the given data structure 
    based on the provided confidence list.

    Args:
        data (Any): Nested data (dict or list) with 'value' fields to update.
        confidence_list (List[Dict[str, Any]]): List of {"value": str, "confidenceScore": float}.

    Returns:
        Any: Updated data with confidence scores.
    """
    confidence_map = {
        entry["value"]: round(entry["confidenceScore"] / 100 if entry["confidenceScore"] > 1 else entry["confidenceScore"], 4)
        for entry in confidence_list
    }
    
    def recursive_update(obj: Any):
        if isinstance(obj, dict):
            for key, value in obj.items():
                if key == "value" and value in confidence_map:
                    obj["confidenceScore"] = confidence_map[value]
                elif isinstance(value, (dict, list)):
                    recursive_update(value)
        elif isinstance(obj, list):
            for item in obj:
                recursive_update(item)

    recursive_update(data)
    return data
