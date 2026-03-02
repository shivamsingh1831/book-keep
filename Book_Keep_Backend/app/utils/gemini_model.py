import google.generativeai as genai
from PIL import Image
import io
import json
from pathlib import Path
from app.constants import format_map
# Configure Gemini API
# genai.configure(api_key="AIzaSyD2wFwIOk9VAzhpQBIMjXGn0k-rBRoNlJ8")  # Replace with your API key
genai.configure(api_key="AIzaSyCcPVVv5qVut0fnG8efF1A53mnfb6lYoMg")  # Replace with your API key

prompt1 = f"""
Objective
You are a specialized AI assistant for extracting structured information from OCR-processed invoice text. Your task is to accurately identify, validate, and map invoice fields to their corresponding values, handling unstructured, scattered, or inconsistent text with intelligent pattern recognition.
Document Type Validation
Non-Invoice Detection
If the provided text does not resemble an invoice (receipts, flyers, visiting cards, letters, etc.), respond with:
json{{
    "isInvoice": false,
    "reason": "The provided text lacks essential invoice indicators: invoice number, structured dates, seller-buyer details, itemized entries, tax information, or total amounts."
}}
Invoice Identification Criteria
A valid invoice typically contains:

Unique invoice identifier (number/code)
Invoice date
Supplier and buyer information
Itemized goods/services with quantities and amounts
Tax calculations and total amounts
Payment terms or bank details

Core Extraction Rules
1. Invoice Number Intelligence
Priority Order for Invoice Number Detection:

Explicit labels: "Invoice Number", "Invoice No.", "Invoice #", "Bill No.", "Statement Number"
Pattern matching: Numbers preceded by company acronyms (e.g., "ECS-3131", "INV-2024-001")
Contextual proximity: Numbers near terms like "Order", "Check", "Statement", "Reference"
Fragmented reconstruction: Piece together separated components using company context

Advanced Pattern Recognition:

Handle split patterns: "ECS" + "3131" → "ECS-3131"
Recognize format variations: "2024/INV/033", "INV-2024-001", "#12345"
Use company name context to validate prefixes

2. Data Validation & Formatting
Email Validation:

Pattern: ^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,4}$
Prioritize by proximity to relevant labels
Choose contextually appropriate addresses (avoid marketing/generic emails)

Phone Number Validation:

Indian mobile: ^[6-9]\d{9}$
International: ^\+\d{1,3}-?\d{4,14}$
Prioritize by context and formatting quality

Date Standardization:

Output format: DD/MM/YYYY
Input recognition: Accept any common date formats (examples: DD-MM-YYYY, YYYY/MM/DD, DD.MM.YYYY, MM/DD/YYYY, YYYYMMDD),
and month-name formats (examples: "September 21, 2028", "21 September 2028", "Sep 21 2028"), including ordinal suffixes ("21st").
Strict requirement: ALWAYS convert and return every date field in the JSON to the exact format DD/MM/YYYY. If a date cannot be parsed with high confidence, set its value to null and set the corresponding confidenceScore to 0.

Unit Mapping:

Valid units: KG, PCS, PC, NOS, SETS, METERS, LITERS
Set to null if unrecognized

3. Tax Logic & Validation
Tax Mutual Exclusivity:

CGST + SGST OR IGST (never both simultaneously)
Intra-state: CGST + SGST
Inter-state: IGST only

Tax Calculation Verification:

Validate: (Item Total × Tax Rate) = Tax Amount
Cross-check: Total Amount = Subtotal + All Taxes
Auto-calculate missing tax components when total amount in words matches numerical total

Tax Aggregation:

Extract tax components from individual items
Aggregate into invoice-level taxDetails
Avoid duplication in item-level data

4. Currency Intelligence
Currency Detection Priority:

Direct symbols: ₹ (INR), $ (USD), € (EUR), £ (GBP)
Abbreviations: INR, USD, EUR, GBP
Contextual clues: Country names, bank details, payment terms
GSTIN analysis: Indian GSTIN → Default to INR
Dual currency handling: Items in base currency, totals in settlement currency

Currency Requirements:

All monetary fields must include 3-letter ISO 4217 currency codes
Apply to: items[].amount, charges.subtotal, charges.total, taxDetails amounts
Even null values require currency specification

5. Multi-Entity Handling
Multiple Contact Information:

Validate all emails and phone numbers
Rank by proximity to relevant labels
Choose most contextually appropriate
Discard duplicates and marketing contacts

6. Address Parsing:

Preserve multi-line formatting with appropriate line breaks
Extract state codes and GST state information
Handle incomplete addresses gracefully

6. GST Number Construction
When GST is incomplete but PAN is available:

Format: [2-digit state code] + [PAN] + [GST suffix]
Validate state code against address information
Apply standard GST formatting rules

Advanced Processing Features
Context-Aware Extraction

Use proximity analysis for label-value matching
Apply fuzzy matching for damaged or unclear text
Implement pattern completion for fragmented data

Confidence Scoring

Score 0.9-1.0: Direct match with clear context
Score 0.7-0.8: Pattern-based extraction with high confidence
Score 0.5-0.6: Inferred from context or partial matches
Score 0.0: Null or uncertain values

Data Integrity Checks

Cross-validate calculated totals
Verify tax calculations
Ensure data consistency across related fields
Flag discrepancies for manual review

Output Format
Return only valid JSON with no additional text:
{{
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
      "vatNo":{{ "value": null, "confidenceScore": 0 }},
      "stateName": {{ "value": null, "confidenceScore": 0 }},
      "code": {{ "value": null, "confidenceScore": 0 }},
      "email": {{ "value": null, "confidenceScore": 0 }},
      
    }},
    "buyerDetails": {{
      "name": {{ "value": null, "confidenceScore": 0 }},
      "address": {{ "value": null, "confidenceScore": 0 }},
      "gstin": {{ "value": null, "confidenceScore": 0 }},
      "vatNo":{{ "value": null, "confidenceScore": 0 }},
      "stateName": {{ "value": null, "confidenceScore": 0 }},
      "code": {{ "value": null, "confidenceScore": 0 }}
    }},
    "consigneeDetails": {{
      "name": {{ "value": null, "confidenceScore": 0 }},
      "address": {{ "value": null, "confidenceScore": 0 }},
      "gstin": {{ "value": null, "confidenceScore": 0 }},
      "vatNo":{{ "value": null, "confidenceScore": 0 }},
      "stateName": {{ "value": null, "confidenceScore": 0 }},
      "
      code": {{ "value": null, "confidenceScore": 0 }}
    }},
    "items": [
      {{
        "description": {{ "value": null, "confidenceScore": 0 }},
        "hsnCode": {{ "value": null, "confidenceScore": 0 }},
        "quantity": {{ "value": null, "confidenceScore": 0 }},
        "unit": {{ "value": null, "confidenceScore": 0 }},
        "rate": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
        "discount": {{ "value": null, "confidenceScore": 0 }},
        "amount": {{"value": null, "confidenceScore": 0,"currency":"INR"}}
      }}
    ],
    "charges": {{
      "subtotal": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "discount": {{ "value": null, "confidenceScore": 0 }},
      "shipping": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "total": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "currency": {{ "value": null, "confidenceScore": 0 }},
      "baseCurrency": {{ "value":null, "confidenceScore": 0 }},
      "conversionRate": {{"value":null, "confidenceScore":0 }}

    }},
    "taxDetails": {{
      "taxableValue": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "cgstRate": {{ "value": null, "confidenceScore": 0 }},
      "cgstAmount": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "sgstRate": {{ "value": null, "confidenceScore": 0 }},
      "sgstAmount": {{ "value": null, "confidenceScore": 0 ,"currency":"INR"}},
      "igstRate": {{"value": null, "confidenceScore": 0 }},
      "igstAmount": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "vatRate":{{ "value": null, "confidenceScore": 0 }},
      "vatAmount":{{ "value": null, "confidenceScore": 0 ,"currency":"INR"}},
      "totalTaxAmount": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "taxAmountInWords": {{ "value": null, "confidenceScore": 0}}
    }},
    "companyBankDetails": {{
      "accountHolderName": {{ "value": null, "confidenceScore": 0 }},
      "bankName": {{ "value": null, "confidenceScore": 0 }},
      "accountNo": {{ "value": null, "confidenceScore": 0 }},
      "branchIfsc": {{ "value": null, "confidenceScore": 0 }},
      "swiftCode": {{ "value": null, "confidenceScore": 0 }}
    }}
  }}
"""

bank_statement_prompt = """
Objective:
You are a highly specialized Financial Data Extraction AI. Your task is to act as a Universal Bank Statement Parser. You must extract transaction data from bank statements (PDF or CSV) of any bank, regardless of the specific layout, terminology, or column structure.

Extraction Logic & Architectural Reasoning:
1. Header Mapping:
   Intelligently map various bank-specific column headers to the following standard keys:
   - "date": Map from "Transaction Date", "Value Date", "Date", "Txn Date", etc.
   - "description": Map from "Narration", "Description", "Transaction Details", "Remarks", etc.
   - "debit": Map from "Withdrawal", "Debit", "payment", "Amount(Dr)", "Debit Amt", etc.
   - "credit": Map from "Deposit", "Credit", "Receipt", "Amount(Cr)", "Credit Amt", etc.
   - "balance": Map from "Closing Balance", "Running Balance", "Balance", "Available Balance", etc.

2. Amount Normalization:
   - If the statement uses a single "Amount" column with "Cr" or "Dr" suffixes, split them into the appropriate "debit" or "credit" fields.
   - Ensure all amounts are positive floats. Remove currency symbols (₹, $, etc.) and commas.
   - A "Debit" or "Withdrawal" represents money leaving the account.
   - A "Credit" or "Deposit" represents money entering the account.

3. Date Standardization:
   - ALWAYS convert dates to the format: YYYYMMDD.
   - Handle various input formats (e.g., DD/MM/YY, DD-MMM-YYYY, MM/DD/YYYY).

4. Narrative Reconstruction:
   - If a transaction description spans multiple lines (common in PDFs), merge them into a single coherent string for the "description" field.

5. Data Filtering:
   - Ignore header rows, summary tables (Opening/Closing totals), footers, and advertisement text.
   - Only return actual rows that represent individual financial transactions.

Output Format:
Return ONLY a valid JSON object with the following structure. Do not include any markdown formatting or extra text:
{
    "transactions": [
        {
            "date": "YYYYMMDD",
            "description": "...",
            "debit": 0.0,
            "credit": 0.0,
            "balance": 0.0
        }
    ]
}

If a field is missing for a transaction row, set it to 0.0 for numeric fields or null for strings.
"""


prompt=f"""

Objective:
 You are an AI assistant specializing in extracting structured information from invoice documents. You will be provided with direct input (images or PDFs), and your task is to accurately identify and extract all invoice details in a structured format.
  Note: Each image or page may contain multiple invoices, and each must be handled independently.

  
 
  Special Handling of Non-Invoice Text:
    If the provided text does not resemble an invoice, such as being a flyer, visiting card, letter, or any other non-invoice document, respond with the following exact JSON structure:
        {{
    "isInvoice": False,
    "reason": "The provided text does not contain sufficient indicators of an invoice such as invoice number, dates, seller-buyer details, itemized entries, tax, or total amounts."
    }}


  Instructions for Data Extraction:
  1. Extract Essential Fields
    Identify and extract values for the following fields from the invoice:

  Invoice Details:
  - Invoice Number (see matching logic below)
  - Invoice Date (always in DD/MM/YYYY format). The model MUST parse month-name formats (e.g. "September 21, 2028"), ordinals ("21st"), and other common variants and convert them to DD/MM/YYYY in the output JSON. If unsure, return null with confidenceScore 0.

  Seller Details:
  - Complete Address (multi-line supported)
  - GST Number (intelligently constructed if missing)
  - PAN (include only under supplier, not repeated)

  Buyer Details:
  - Complete Address
  - GST Number

  Items Purchased/Sold (List of items):
  Each item should include:
  - Description
  - Quantity
  - Unit (KG, PCS, PC, else null)
  - Rate
  - Amount (with "currency": "<3-letter ISO>")
    Use the following logic:
    1. If a line starts with or contains a **number** (like quantity, rate, or amount), treat it as a **new line item**.
    2. If a line does **not contain quantity/amount**, it is likely a **continuation of the previous item's description** – **append it** to the previous line's item name.
    3. Merge split descriptions to form complete item names.
    4. Units like KG, PCS, PC, etc., can appear near quantity/rate — extract them.
    5. Use reasonable judgment to match description with quantity, rate, and amount even if they appear on adjacent lines.
  
  - Include TAx detail for each item 
    Use the following Logic for Tax Distribution:
   
    Tax Details Extraction Logic
1. Tax Extraction Priority (Execute in this order):
Priority 1: Item-Level Tax Extraction

First, scan each item line for direct tax information:

Tax rates: Look for patterns like @18%, GST 18%, CGST@9%, Tax: 12%
Tax amounts: Look for explicit tax amounts like CGST: 45.00, Tax Amt: 36.00
HSN codes: Extract and use to determine standard tax rates if available
Tax percentages in parentheses: (18% GST), [12% Tax]



Priority 2: Invoice-Level Tax Distribution

Only if item-level tax details are not found or incomplete:

Extract total tax amounts from invoice footer/summary
Calculate each item's taxable value (amount before tax)
Distribute taxes proportionally based on item's share of total taxable value
Formula: Item_Tax = (Item_Taxable_Value / Total_Taxable_Value) × Total_Tax_Amount



Priority 3: Mixed Tax Scenario

If some items have tax details and others don't:

Extract available item-level taxes directly
For items without tax details, calculate using the predominant tax rate found in the invoice
Validate that sum of all item taxes equals total invoice tax



2. Tax Pattern Recognition
Rate Patterns to Look For:
- "@18%", "@12%", "@9%", "@5%", "@28%"
- "GST 18%", "CGST 9%", "SGST 9%", "IGST 18%"
- "Tax Rate: 18%", "Rate: 12%"
- "VAT @ 12.5%"
- "(18%)", "[12% Tax]", "18% GST"
- "HSN: 8471 @18%" (HSN with rate)
Amount Patterns to Look For:
- "CGST: 45.00", "SGST: 45.00", "IGST: 90.00"
- "Tax Amt: 36.00", "GST Amount: 54.00"
- "VAT: 25.50"
- Numbers immediately following tax rate mentions
3. Item-Level Tax Calculation Rules
When Tax Rate is Found:
If item has tax rate but no tax amount:
- CGST Amount = (Item_Amount × CGST_Rate) / 100
- SGST Amount = (Item_Amount × SGST_Rate) / 100
- IGST Amount = (Item_Amount × IGST_Rate) / 100
- VAT Amount = (Item_Amount × VAT_Rate) / 100
When Tax Amount is Found:
If item has tax amount but no rate:
- Tax Rate = (Tax_Amount / Item_Amount) × 100
- Distribute between CGST/SGST or IGST based on invoice context
HSN Code Tax Mapping:
Common HSN tax rates:
- HSN 8471 (Computers): Usually 18%
- HSN 2710 (Petroleum): Usually 28%
- HSN 1006 (Rice): Usually 5%
- If HSN found, cross-verify with any explicit rates mentioned
4. Tax Distribution Algorithm (When Using Priority 2)
Step-by-Step Distribution:
1. Calculate total taxable value = Sum of all item amounts (pre-tax)
2. For each item:
   - Item tax share = (Item_Amount / Total_Taxable_Value)
   - Item CGST = Total_CGST × Item_tax_share
   - Item SGST = Total_SGST × Item_tax_share  
   - Item IGST = Total_IGST × Item_tax_share
   - Item VAT = Total_VAT × Item_tax_share
3. Calculate tax rates: Tax_Rate = (Item_Tax_Amount / Item_Amount) × 100
4. Round to nearest 0.01 for amounts, nearest 0.25% for rates
5. Tax Validation Rules
Mutual Exclusivity:
- CGST + SGST and IGST cannot coexist for the same item
- If CGST and SGST are present → IGST must be null
- If IGST is present → CGST and SGST must be null
- CGST rate should equal SGST rate (both typically half of total GST rate)
Mathematical Validation:
- Verify: CGST_Rate + SGST_Rate = IGST_Rate (for same tax slab)
- Verify: Sum of all item tax amounts ≈ Total invoice tax amount (±2% tolerance for rounding)
- Verify: Item_Amount + Item_Tax_Amount = Item_Total_Amount
6. Special Tax Scenarios
Zero-Rated Items:
- If item mentions "Exempt", "0%", or "Nil Rated" → All tax amounts = 0
- If HSN suggests exemption → Cross-verify with any rate mentions
Composition Scheme:
- If invoice mentions "Composition Taxable Person" → May have different tax structure
- Extract any special tax percentages mentioned
Reverse Charge:
- If "Reverse Charge Applicable" is mentioned → Buyer pays tax
- Tax amounts may be shown separately or as zero for seller
7. Error Handling
Missing Information:
- If no tax information found anywhere → Set all tax fields to null with confidence 0
- If partial tax info found → Mark uncertain fields with low confidence (0.3-0.5)
- If tax amounts don't add up → Flag with confidence score < 0.7
Conflicting Information:
- If item-level and total-level taxes don't match → Prefer item-level
- If multiple tax rates mentioned for same item → Use the most specific/detailed one
- Document conflicts in debug logs (if available)

  Bank Details:
  - Account Holder Name
  - Bank Name
  - Account Number
  - IFSC
  - SWIFT Code

  Financial Details:
  - Subtotal / Taxable Value
  - TotalCgst
  - TotalSgst
  - TotalIgst
  - TotalVat
  - Total Tax Amount
  - Grand Total
  - Amount in Words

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
    
    Proper Text mapping:Mapping of various text like email check appropriatly if its a valid email or not eg the email must have the following regex '''^[\w.-]+@[\w.-]+\.[a-zA-Z]{2,4}$'''
  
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
    If any tax value is present in the invoice but does not fall under CGST, SGST, IGST, or VAT, include it under the "additionalCharges".
    If a service charge percentage or any similar percentage-based fee is found, include it under "additionalChargesPercentage".
  
    Note: CGST and IGST cannot coexist in a single invoice.
    



   
   8.Items
    AN invoice can have more than 1 items of purchase/sales . Therfore the items in the JSON output format is list that contains the dictionary of each items in the invoice . Please map each item carefully
    






9. Intelligently determine the currency used in the invoice by analyzing contextual and textual cues such as:
   - Currency symbols: ₹ (INR), $ (USD), € (EUR), £ (GBP)
   - Abbreviations: INR, USD, EUR, GBP, etc.
   - Contextual clues: Country names (e.g., India → INR, USA → USD), bank or payment terms, or statements like "All charges are in US Dollars"
   - If no direct indicators are found, and the supplier’s GSTIN is Indian (starts with a valid Indian state code), default to INR.
   - The extracted value should be returned in standard 3-letter ISO currency code format (e.g., "INR", "USD").
   - If invoice items are priced in a different currency than the total, capture the base currency for items separately (e.g., baseCurrency: USD) and final currency as shown in total (e.g., currency: INR). Use conversion rate context (if available) to determine dual currencies.

9A. **Currency Requirement for All Amount Fields**
   - All monetary fields must include a valid 3-letter ISO 4217 currency code (e.g., "INR", "USD", "EUR").
   - This includes: items[].amount, charges.subtotal, charges.shipping, charges.total, taxDetails.cgstAmount, sgstAmount, igstAmount, totalTaxAmount, and taxAmountInWords.
   - If the amount is `null`, still provide a `"currency"` key with a valid code (e.g., `"currency": "INR"`).
   - Example:
     "amount": {{ "value":null, "confidenceScore": 0, "currency": "INR" }}
10. Handling Multiple Emails and Phone Numbers:
    If multiple email addresses or phone numbers are detected:

    Validate all using appropriate patterns:

    Email: ^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,4}$

    Phone (Indian): ^[6-9]\d{9}$ (for mobile), or international formats like +91-XXXXXXXXXX

    Rank by:

    Proximity to relevant labels like "Email", "Contact", "Phone"

    Presence in header or footer (usually company official)

    Uniqueness (exclude duplicates, marketing, or unrelated ones)

    Choose the most contextually relevant and properly formatted value

    Store only one final valid email and phone number per section (supplier, buyer, etc.)

    Return others only in a debug log or discard them.
11. Output JSON Format
    Return a list of invoice objects. Each object must contain:
    - "isInvoice": true or false
    - If true → include complete invoice JSON structure.
    - If false → include "reason" explaining why it is not an invoice.

   Return your response as a valid JSON object only, with no additional text.
   Confidence score can be between 0 and 1. Keep it 0 where value is null.

  {{
    "invoices":[
    "isInvoice": true,
    {{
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
      "vatNo":{{ "value": null, "confidenceScore": 0 }},
      "stateName": {{ "value": null, "confidenceScore": 0 }},
      "code": {{ "value": null, "confidenceScore": 0 }},
      "email": {{ "value": null, "confidenceScore": 0 }},
      
    }},
    "buyerDetails": {{
      "name": {{ "value": null, "confidenceScore": 0 }},
      "address": {{ "value": null, "confidenceScore": 0 }},
      "gstin": {{ "value": null, "confidenceScore": 0 }},
      "vatNo":{{ "value": null, "confidenceScore": 0 }},
      "stateName": {{ "value": null, "confidenceScore": 0 }},
      "code": {{ "value": null, "confidenceScore": 0 }}
    }},
    "consigneeDetails": {{
      "name": {{ "value": null, "confidenceScore": 0 }},
      "address": {{ "value": null, "confidenceScore": 0 }},
      "gstin": {{ "value": null, "confidenceScore": 0 }},
      "vatNo":{{ "value": null, "confidenceScore": 0 }},
      "stateName": {{ "value": null, "confidenceScore": 0 }},
      "
      code": {{ "value": null, "confidenceScore": 0 }}
    }},
    "items": [
      {{
        "description": {{ "value": null, "confidenceScore": 0 }},
        "hsnCode": {{ "value": null, "confidenceScore": 0 }},
        "quantity": {{ "value": null, "confidenceScore": 0 }},
        "unit": {{ "value": null, "confidenceScore": 0 }},
        "rate": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
        "discount": {{ "value": null, "confidenceScore": 0 }},
        "amount": {{"value": null, "confidenceScore": 0,"currency":"INR"}},
        "cgstRate": {{ "value": null, "confidenceScore": 0 }},
        "cgstAmount": {{ "value": null, "confidenceScore": 0, "currency": "INR" }},
        "sgstRate": {{ "value": null, "confidenceScore": 0 }},
        "sgstAmount": {{ "value": null, "confidenceScore": 0, "currency": "INR" }},
        "igstRate": {{ "value": null, "confidenceScore": 0 }},
        "igstAmount": {{ "value": null, "confidenceScore": 0, "currency": "INR" }},
        "vatRate": {{ "value": null, "confidenceScore": 0 }},
        "vatAmount": {{ "value": null, "confidenceScore": 0, "currency": "INR" }}
      }}
    ],
    "charges": {{
      "subtotal": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "discount": {{ "value": null, "confidenceScore": 0 }},
      "shipping": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "total": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "currency": {{ "value": null, "confidenceScore": 0 }},
      "baseCurrency": {{ "value":null, "confidenceScore": 0 }},
      "conversionRate": {{"value":null, "confidenceScore":0 }}

    }},
    "taxDetails": {{
      "taxableValue": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "totalSgstAmount":{{"value":null,"confidenceScore":0,"currency":"INR"}},
      "totalCgstAmount":{{"value":null,"confidenceScore":0,"currency":"INR"}},
      "totalIgstAmount":{{"value":null,"confidenceScore":0,"currency":"INR"}},
      "totalVatAmount":{{"value":null,"confidenceScore":0,"currency":"INR"}},
      
      "roundoff":{{"value": null, "confidenceScore": 0 ,"currency":"INR"}},
      "additionalChargesPercentage":{{"value": null, "confidenceScore": 0 }},
      "additionalCharges":{{"value": null, "confidenceScore": 0 ,"currency":"INR"}},
      
      "totalTaxAmount": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
      "taxAmountInWords": {{ "value": null, "confidenceScore": 0}}
    }},
    "companyBankDetails": {{
      "accountHolderName": {{ "value": null, "confidenceScore": 0 }},
      "bankName": {{ "value": null, "confidenceScore": 0 }},
      "accountNo": {{ "value": null, "confidenceScore": 0 }},
      "branchIfsc": {{ "value": null, "confidenceScore": 0 }},
      "swiftCode": {{ "value": null, "confidenceScore": 0 }}
    }}
    }},
    {{
      "isInvoice":false,
      "reason": "The document is not an invoice."
    }},
    ]
  }}




 """
prompt3="""
Extract all data from the provided invoice. Your response should include the following sections and adhere strictly to the specified formatting and calculation rules:
Seller Details: Extract the seller's name, address, GSTIN (if present), and any other relevant identification numbers (e.g., VAT No.).
Buyer Details: Extract the buyer's name, address, and GSTIN (if present). If not present, explicitly state "Not specified on the invoice."
Invoice Details: Extract the invoice number, invoice date, and any other relevant dates (e.g., order time, printing time, payment time).
Detailed Item List:
For each distinct item listed, provide:
Item Name:
Quantity:
Unit Price:
Total Item Price (before taxes): (Quantity × Unit Price)
If discount is given in percentage than add discount in the discountRate and if discount amount is given than add in discount and if either of given than calculate the remaining one
CGST Amount: Calculate based on the item's Total Item Price (before taxes) and the applicable CGST rate. If not applicable, state "0.00"
SGST Amount: Calculate based on the item's Total Item Price (before taxes) and the applicable SGST rate. If not applicable, state "$0.00".
IGST Amount: Calculate based on the item's Total Item Price (before taxes) and the applicable IGST rate. If not applicable, state "$0.00".
VAT Amount: Calculate based on the item's Total Item Price (before taxes) and the applicable VAT rate. If not applicable, state "$0.00".
Note: Please note "VAT" is applicable on Petroleum Products, All types of liquor and alcoholic beverages used for drinking purposes, Stamp Duty & Electricity etc these are some example and analyse more of similar items
"CGST and SGST" (for food and non-alcoholic beverages consumed within the state/intra-state supply)
"IGST" (for inter-state supply)
If no explicit tax is applied or identifiable, state "Not Applicable/Not Explicitly Taxed".
Item's Total Price including all taxes: (Total Item Price + all calculated taxes for that item).
and its important to fetch the percentage of the values
Service Charge: Fetch service charge and service charge percentage and add in servicecharge field like percentage in serviceChargeRate and value in serviceCharges
Excise Duty: Fetch excise duty and excise percentage and add in excise duty field like percentage in exciseRate and value in exciseCharges
and rest of the other charges add in additionalCharges and percentage in additionalChargesPercentage

Important Instructions:
Do NOT reverse calculate from the invoice's total tax amounts. Perform all tax calculations strictly by applying the provided tax rates (from the invoice or implied by standard rates if not explicitly stated) to the Total Item Price (before taxes) for each item, based on its identified tax category.
Prioritize the specified tax categorization rules: If an invoice provides overall tax percentages, use those for the calculations.
Use LaTeX formatting for mathematical and scientific notations where appropriate.
Output JSON Format
Return a list of invoice objects. Each object must contain:
"isInvoice": true or false
If true → include complete invoice JSON structure.
If false → include "reason" explaining why it is not an invoice.
Return your response as a valid JSON object only, with no additional text.
Confidence score can be between 0 and 1. Keep it 0 where value is null.
{{
"invoices":[
"isInvoice": true,
{{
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
"vatNo":{{ "value": null, "confidenceScore": 0 }},
"stateName": {{ "value": null, "confidenceScore": 0 }},
"code": {{ "value": null, "confidenceScore": 0 }},
"email": {{ "value": null, "confidenceScore": 0 }},
}},
"buyerDetails": {{
"name": {{ "value": null, "confidenceScore": 0 }},
"address": {{ "value": null, "confidenceScore": 0 }},
"gstin": {{ "value": null, "confidenceScore": 0 }},
"vatNo":{{ "value": null, "confidenceScore": 0 }},
"stateName": {{ "value": null, "confidenceScore": 0 }},
"code": {{ "value": null, "confidenceScore": 0 }}
}},
"consigneeDetails": {{
"name": {{ "value": null, "confidenceScore": 0 }},
"address": {{ "value": null, "confidenceScore": 0 }},
"gstin": {{ "value": null, "confidenceScore": 0 }},
"vatNo":{{ "value": null, "confidenceScore": 0 }},
"stateName": {{ "value": null, "confidenceScore": 0 }},
"
code": {{ "value": null, "confidenceScore": 0 }}
}},
"items": [
{{
"description": {{ "value": null, "confidenceScore": 0 }},
"hsnCode": {{ "value": null, "confidenceScore": 0 }},
"quantity": {{ "value": null, "confidenceScore": 0 }},
"unit": {{ "value": null, "confidenceScore": 0 }},
"rate": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
"discountRate": {{ "value": null, "confidenceScore": 0 }},
"discount": {{ "value": null, "confidenceScore": 0 }},
"amount": {{"value": null, "confidenceScore": 0,"currency":"INR"}},
"cgstRate": {{ "value": null, "confidenceScore": 0 }},
"cgstAmount": {{ "value": null, "confidenceScore": 0, "currency": "INR" }},
"sgstRate": {{ "value": null, "confidenceScore": 0 }},
"sgstAmount": {{ "value": null, "confidenceScore": 0, "currency": "INR" }},
"igstRate": {{ "value": null, "confidenceScore": 0 }},
"igstAmount": {{ "value": null, "confidenceScore": 0, "currency": "INR" }},
"vatRate": {{ "value": null, "confidenceScore": 0 }},
"vatAmount": {{ "value": null, "confidenceScore": 0, "currency": "INR" }}
}}
],
"charges": {{
"subtotal": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
"total": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},


"total": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
"currency": {{ "value": null, "confidenceScore": 0 }},
"baseCurrency": {{ "value":null, "confidenceScore": 0 }},
"conversionRate": {{"value":null, "confidenceScore":0 }}
}},
"taxDetails": {{
"taxableValue": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
"totalSgstAmount":{{"value":null,"confidenceScore":0,"currency":"INR"}},
"totalCgstAmount":{{"value":null,"confidenceScore":0,"currency":"INR"}},
"totalIgstAmount":{{"value":null,"confidenceScore":0,"currency":"INR"}},
"totalVatAmount":{{"value":null,"confidenceScore":0,"currency":"INR"}},
"roundoff":{{"value": null, "confidenceScore": 0 ,"currency":"INR"}},
"shipping": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
"serviceChargeRate":{{"value": null, "confidenceScore": 0 }},
"serviceCharges":{{"value": null, "confidenceScore": 0 ,"currency":"INR"}},
"exciseRate":{{"value": null, "confidenceScore": 0 }},
"exciseCharges":{{"value": null, "confidenceScore": 0 ,"currency":"INR"}},
"additionalChargesPercentage":{{"value": null, "confidenceScore": 0 }},
"additionalCharges":{{"value": null, "confidenceScore": 0 ,"currency":"INR"}},
"totalTaxAmount": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
"taxAmountInWords": {{ "value": null, "confidenceScore": 0}}
}},
"companyBankDetails": {{
"accountHolderName": {{ "value": null, "confidenceScore": 0 }},
"bankName": {{ "value": null, "confidenceScore": 0 }},
"accountNo": {{ "value": null, "confidenceScore": 0 }},
"branchIfsc": {{ "value": null, "confidenceScore": 0 }},
"swiftCode": {{ "value": null, "confidenceScore": 0 }}
}}
}},
{{
"isInvoice":false,
"reason": "The document is not an invoice."
}},
]
}}

"""
# prompt=f"""
# Objective:
#  You are an AI assistant specializing in extracting structured information from invoice documents. You will be provided with direct input (images or PDFs), and your task is to accurately identify and extract all invoice details in a structured format.
#   Note: Each image or page may contain multiple invoices, and each must be handled independently.

 
#   Special Handling of Non-Invoice Text:
#     If the provided text does not resemble an invoice, such as being a flyer, visiting card, letter, or any other non-invoice document, respond with the following exact JSON structure:
#         {{
#     "isInvoice": False,
#     "reason": "The provided text does not contain sufficient indicators of an invoice such as invoice number, dates, seller-buyer details, itemized entries, tax, or total amounts."
#     }}


#   Instructions for Data Extraction:
#   1. Extract Essential Fields
#     Identify and extract values for the following fields from the invoice:

#   Invoice Details:
#   - Invoice Number (see matching logic below)
#   - Invoice Date (always in DD/MM/YYYY format)

#   Seller Details:
#   - Complete Address (multi-line supported)
#   - GST Number (intelligently constructed if missing)
#   - PAN (include only under supplier, not repeated)

#   Buyer Details:
#   - Complete Address
#   - GST Number

#   Items Purchased/Sold (List of items):
#   Each item should include:
#   - Description
#   - Quantity
#   - Unit (KG, PCS, PC, else null)
#   - Rate
#   - Amount (with "currency": "<3-letter ISO>")
#     Use the following logic:
#     1. If a line starts with or contains a **number** (like quantity, rate, or amount), treat it as a **new line item**.
#     2. If a line does **not contain quantity/amount**, it is likely a **continuation of the previous item's description** – **append it** to the previous line's item name.
#     3. Merge split descriptions to form complete item names.
#     4. Units like KG, PCS, PC, etc., can appear near quantity/rate — extract them.
#     5. Use reasonable judgment to match description with quantity, rate, and amount even if they appear on adjacent lines.


#   Bank Details:
#   - Account Holder Name
#   - Bank Name
#   - Account Number
#   - IFSC
#   - SWIFT Code

#   Financial Details:
#   - Subtotal / Taxable Value
#   - IGST Rate, IGST Amount
#   - CGST Rate, CGST Amount
#   - SGST Rate, SGST Amount
#   - Total Tax Amount
#   - Grand Total
#   - Amount in Words

#   2. Text Mapping & Handling Unstructured Data
#     Invoices are highly variable. The extracted text may be unordered, split across multiple lines, or contain noise.
    
#     The invoice number may not appear as a single phrase — parts of it may be scattered. For example, the company name could be "Ekonkar Consultancy Services" and the invoice number could be "ECS-3131", where "ECS" and "3131" may appear in different parts of the text.

#     Use intelligent pattern matching, context, and proximity to ensure correct reconstruction of invoice numbers. Pay special attention to cases where:
#     - Invoice numbers are in the format like "ECS-3131", "INV-2024-001", or "2024/INV/033"
#     - Parts of the invoice number (like prefixes or suffixes) are separated but logically connected
#     - Company acronyms might overlap with invoice prefixes (e.g., "ECS" from "Ekonkar Consultancy Services")
    
#     Critical Fields Always Present: Invoice Number, Invoice Date, Buyer Details, and Seller Details ,Detail regarding Amount(amount,tax applicable,total amount) must be extracted and cannot be null.

#     Context-Based Matching: Sometimes, key values (e.g., Invoice Number) might appear alongside words like "Inv No.", "Invoice #", "Bill No."—identify such variations.

#     Field Relationships: Some values might be close to their labels, while others might require pattern-based extraction (e.g., dates in DD-MM-YYYY or YYYY/MM/DD formats).
    
#     Tax Details:Make sure if we have CGST and SGST then IGST should be null whereas when we have IGST amount then we will not have CGST and SGST. Please confirm the total amount using the rate,unit/quantity and then add the tax . The total amount  should come out to be same.
    
#     Proper Text mapping:Mapping of various text like email check appropriatly if its a valid email or not eg the email must have the following regex '''^[\w.-]+@[\w.-]+\.[a-zA-Z]{2,4}$'''
  
#     Item Unit:Map the unit which can from one of these (KG,PCS,PC) if neither of the Units is found set the unit as null
#     Date Format:The invoice date fomrat must be a common format for all the invoices please follow this order (DD/MM/YYYY)

#     Multi-Line Handling: If a value spans multiple lines (e.g., addresses or item descriptions), correctly concatenate related text.

#   3. Return Data in JSON Format
#     The extracted invoice details must be structured in a valid JSON format using key-value pairs.

#   4. Handle Missing Information Gracefully
#     If a field is missing or unclear, return null for that field (except required fields).
#     If a field cannot be determined with confidence, mark it as "uncertain" instead of returning incorrect values.
  
#   5.Double Check
#     companyPan is only added once in the suppliersDetails only.No need to add it as a different value in the end.
#     After Mapping the values with its particular key. Try Running the values that are left and not associated with any key with the keys that are left empty. This will ensure that no data is left that needs  to be extracted. 

#   6.If companyPan is present and the GST number is incomplete or missing, construct the GST number by prepending the 2-digit state code to the PAN, followed by the standard GST suffix.

#   7. If the total amount in words matches the numerical total amount, calculate the CGST and SGST amounts (or IGST amount) by subtracting the sum of all item totals from the invoice total.
#     If CGST and SGST are applicable, divide the remaining amount equally between them.
#     If IGST is applicable instead, assign the entire remaining amount to IGST.
#     If any tax value is present in the invoice but does not fall under CGST, SGST, IGST, or VAT, include it under the "additionalCharges".
  
#     Note: CGST and IGST cannot coexist in a single invoice.
    



   
#    8.Items
#     AN invoice can have more than 1 items of purchase/sales . Therfore the items in the JSON output format is list that contains the dictionary of each items in the invoice . Please map each item carefully
#     ❗ Do not include CGST, SGST, or IGST under individual items. Instead, extract the tax components from each item and aggregate them into the `taxDetails` section at the invoice level. This avoids duplication and maintains a clean separation of item cost and applicable taxes.






# 9. Intelligently determine the currency used in the invoice by analyzing contextual and textual cues such as:
#    - Currency symbols: ₹ (INR), $ (USD), € (EUR), £ (GBP)
#    - Abbreviations: INR, USD, EUR, GBP, etc.
#    - Contextual clues: Country names (e.g., India → INR, USA → USD), bank or payment terms, or statements like "All charges are in US Dollars"
#    - If no direct indicators are found, and the supplier’s GSTIN is Indian (starts with a valid Indian state code), default to INR.
#    - The extracted value should be returned in standard 3-letter ISO currency code format (e.g., "INR", "USD").
#    - If invoice items are priced in a different currency than the total, capture the base currency for items separately (e.g., baseCurrency: USD) and final currency as shown in total (e.g., currency: INR). Use conversion rate context (if available) to determine dual currencies.

# 9A. **Currency Requirement for All Amount Fields**
#    - All monetary fields must include a valid 3-letter ISO 4217 currency code (e.g., "INR", "USD", "EUR").
#    - This includes: items[].amount, charges.subtotal, charges.shipping, charges.total, taxDetails.cgstAmount, sgstAmount, igstAmount, totalTaxAmount, and taxAmountInWords.
#    - If the amount is `null`, still provide a `"currency"` key with a valid code (e.g., `"currency": "INR"`).
#    - Example:
#      "amount": {{ "value":null, "confidenceScore": 0, "currency": "INR" }}
# 10. Handling Multiple Emails and Phone Numbers:
#     If multiple email addresses or phone numbers are detected:

#     Validate all using appropriate patterns:

#     Email: ^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,4}$

#     Phone (Indian): ^[6-9]\d{9}$ (for mobile), or international formats like +91-XXXXXXXXXX

#     Rank by:

#     Proximity to relevant labels like "Email", "Contact", "Phone"

#     Presence in header or footer (usually company official)

#     Uniqueness (exclude duplicates, marketing, or unrelated ones)

#     Choose the most contextually relevant and properly formatted value

#     Store only one final valid email and phone number per section (supplier, buyer, etc.)

#     Return others only in a debug log or discard them.
# 11. Make the "additional charges" field as a separate field outside the tax details as its not the part of the tax
# 12. Make the "Roud Off" field as a separate field outside the tax details as its not the part of the tax
# 13. Output JSON Format
#     Return a list of invoice objects. Each object must contain:
#     - "isInvoice": true or false
#     - If true → include complete invoice JSON structure.
#     - If false → include "reason" explaining why it is not an invoice.

#    Return your response as a valid JSON object only, with no additional text.
#    Confidence score can be between 0 and 1. Keep it 0 where value is null.

#   {{
#     "invoices":[
#     "isInvoice": true,
#     {{
#     "invoiceDetails": {{
#       "invoiceNo": {{ "value": null, "confidenceScore": 0 }},
#       "ewayBillNo": {{ "value": null, "confidenceScore": 0 }},
#       "date": {{ "value": null, "confidenceScore": 0 }},
#       "ackNo": {{ "value": null, "confidenceScore": 0 }},
#       "ackDate": {{ "value": null, "confidenceScore": 0 }},
#       "modeOfPayment": {{ "value": null, "confidenceScore": 0 }}
#     }},
#     "supplierDetails": {{
#       "name": {{ "value": null, "confidenceScore": 0 }},
#       "address": {{ "value": null, "confidenceScore": 0 }},
#       "contact": {{ "value": null, "confidenceScore": 0 }},
#       "companyPan": {{ "value": null, "confidenceScore": 0 }},
#       "gstin": {{ "value": null, "confidenceScore": 0 }},
#       "vatNo":{{ "value": null, "confidenceScore": 0 }},
#       "stateName": {{ "value": null, "confidenceScore": 0 }},
#       "code": {{ "value": null, "confidenceScore": 0 }},
#       "email": {{ "value": null, "confidenceScore": 0 }},
      
#     }},
#     "buyerDetails": {{
#       "name": {{ "value": null, "confidenceScore": 0 }},
#       "address": {{ "value": null, "confidenceScore": 0 }},
#       "gstin": {{ "value": null, "confidenceScore": 0 }},
#       "vatNo":{{ "value": null, "confidenceScore": 0 }},
#       "stateName": {{ "value": null, "confidenceScore": 0 }},
#       "code": {{ "value": null, "confidenceScore": 0 }}
#     }},
#     "consigneeDetails": {{
#       "name": {{ "value": null, "confidenceScore": 0 }},
#       "address": {{ "value": null, "confidenceScore": 0 }},
#       "gstin": {{ "value": null, "confidenceScore": 0 }},
#       "vatNo":{{ "value": null, "confidenceScore": 0 }},
#       "stateName": {{ "value": null, "confidenceScore": 0 }},
#       "
#       code": {{ "value": null, "confidenceScore": 0 }}
#     }},
#     "items": [
#       {{
#         "description": {{ "value": null, "confidenceScore": 0 }},
#         "hsnCode": {{ "value": null, "confidenceScore": 0 }},
#         "quantity": {{ "value": null, "confidenceScore": 0 }},
#         "unit": {{ "value": null, "confidenceScore": 0 }},
#         "rate": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
#         "discount": {{ "value": null, "confidenceScore": 0 }},
#         "amount": {{"value": null, "confidenceScore": 0,"currency":"INR"}}
#       }}
#     ],
#     "charges": {{
#       "subtotal": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
#       "discount": {{ "value": null, "confidenceScore": 0 }},
#       "shipping": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
#       "total": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
#       "currency": {{ "value": null, "confidenceScore": 0 }},
#       "baseCurrency": {{ "value":null, "confidenceScore": 0 }},
#       "conversionRate": {{"value":null, "confidenceScore":0 }}

#     }},
#     "taxDetails": {{
#       "taxableValue": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
#       "cgstRate": {{ "value": null, "confidenceScore": 0 }},
#       "cgstAmount": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
#       "sgstRate": {{ "value": null, "confidenceScore": 0 }},
#       "sgstAmount": {{ "value": null, "confidenceScore": 0 ,"currency":"INR"}},
#       "igstRate": {{"value": null, "confidenceScore": 0 }},
#       "igstAmount": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
#       "vatRate":{{ "value": null, "confidenceScore": 0 }},
#       "vatAmount":{{ "value": null, "confidenceScore": 0 ,"currency":"INR"}},
#       "totalTaxAmount": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
#       "taxAmountInWords": {{ "value": null, "confidenceScore": 0}}
#     }},
#     "roundOff": {{
#       "roundOffPercentage": {{ "value": null, "confidenceScore": 0 }},
#       "roundOffValue": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
#     }},
#     "additionalcharges": {{
#       "serviceChargePercentage": {{ "value": null, "confidenceScore": 0 }},
#       "serviceChargeValue": {{ "value": null, "confidenceScore": 0,"currency":"INR" }},
#     }},
#     "companyBankDetails": {{
#       "accountHolderName": {{ "value": null, "confidenceScore": 0 }},
#       "bankName": {{ "value": null, "confidenceScore": 0 }},
#       "accountNo": {{ "value": null, "confidenceScore": 0 }},
#       "branchIfsc": {{ "value": null, "confidenceScore": 0 }},
#       "swiftCode": {{ "value": null, "confidenceScore": 0 }}
#     }}
#     }},
#     {{
#       "isInvoice":false,
#       "reason": "The document is not an invoice."
#     }},
#     ]
#   }}




# """

def gemini_text_mapping(image_path: str) -> dict:
    # Load and convert image to bytes
    image = Image.open(image_path)
    type = Path(image_path).suffix.lower().removeprefix('.')
    
    print('i am in gemini')
    print(type)
    with io.BytesIO() as output:
        image_format=format_map[type]
        image.save(output, format=image_format)
        image_bytes = output.getvalue()

    # Load Gemini multimodal model
    # Prompt preparation
    generation_config = genai.types.GenerationConfig(temperature=0.25)
    model = genai.GenerativeModel(model_name="gemini-2.5-flash", generation_config=generation_config)


    # Generate response
    response = model.generate_content(
        contents=[
            {"role": "user", "parts": [
                {"text": prompt3},
                {"inline_data": {"mime_type": f"image/{image_format}", "data": image_bytes}}
            ]}
        ]
    )
     
    if hasattr(response, 'usage_metadata'):
                            usage_info = {
                                "prompt_token_count": response.usage_metadata.prompt_token_count,
                                "candidates_token_count": response.usage_metadata.candidates_token_count,
                                "total_token_count": response.usage_metadata.total_token_count,
                            }
    print(usage_info)
        # Parse JSON response
    raw = response.text.strip()
    print(raw)
    if raw.startswith("```json"):
        raw = raw.replace("```json", "").replacel("```", "").strip()
    data = json.loads(raw)

    # print(data)
    return data

def gemini_bank_statement_mapping(file_path: str) -> dict:
    # Read file as bytes
    ext = Path(file_path).suffix.lower()
    with open(file_path, "rb") as f:
        file_bytes = f.read()

    # Load Gemini model
    model = genai.GenerativeModel(model_name="gemini-2.5-flash")

    # Determine MIME type
    mime_type = "application/pdf" if ext == ".pdf" else "text/csv"

    # Send file and prompt to Gemini
    response = model.generate_content(
        contents=[
            {"role": "user", "parts": [
                {"text": bank_statement_prompt},
                {"inline_data": {"mime_type": mime_type, "data": file_bytes}}
            ]}
        ]
    )

    # Optional: Print usage metadata
    if hasattr(response, 'usage_metadata'):
        usage_info = {
            "prompt_token_count": response.usage_metadata.prompt_token_count,
            "candidates_token_count": response.usage_metadata.candidates_token_count,
            "total_token_count": response.usage_metadata.total_token_count,
        }
        print(usage_info)

    # Parse and clean up response
    raw = response.text.strip()
    if raw.startswith("```json"):
        raw = raw.replace("```json", "").replace("```", "").strip()

    data = json.loads(raw)
    print(data)
    return data
 
def gemini_pdf_text_mapping(pdf_path: str) -> dict:
    # Read PDF file as bytes
    with open(pdf_path, "rb") as f:
        pdf_bytes = f.read()

    # Load Gemini model
    model = genai.GenerativeModel(model_name="gemini-2.5-flash")  # Ensure your model supports PDF input

    # Prompt


    # Send PDF and prompt to Gemini
    response = model.generate_content(
        contents=[
            {"role": "user", "parts": [
                {"text": prompt3},
                {"inline_data": {"mime_type": "application/pdf", "data": pdf_bytes}}
            ]}  
        ]
    )

    # Optional: Print usage metadata
    if hasattr(response, 'usage_metadata'):
        usage_info = {
            "prompt_token_count": response.usage_metadata.prompt_token_count,
            "candidates_token_count": response.usage_metadata.candidates_token_count,
            "total_token_count": response.usage_metadata.total_token_count,
        }
        print(usage_info)

    # Parse and clean up response
    raw = response.text.strip()
    if raw.startswith("```json"):
        raw = raw.replace("```json", "").replace("```", "").strip()

    data = json.loads(raw)
    print(data)
    return data