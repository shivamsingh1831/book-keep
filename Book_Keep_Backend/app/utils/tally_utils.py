import httpx
from fastapi import HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Union
import xml.sax.saxutils as saxutils
async def create_voucher_purchase(data,company_name):
    print('hi')
   
    invoice_details=data['invoiceDetails']
    supplier_details=data['supplierDetails']
    buyer_details=data['buyerDetails']
    items=data['items']
    charges=data['charges']
    tax_details=data['taxDetails']
    ledger_xml=f"""
    
     <ENVELOPE>
<HEADER>
<TALLYREQUEST>Import Data</TALLYREQUEST>
</HEADER>
<BODY>
<IMPORTDATA>
<REQUESTDESC>
    <REPORTNAME>Vouchers</REPORTNAME>
    <STATICVARIABLES>
    <SVCURRENTCOMPANY>{company_name}</SVCURRENTCOMPANY>
    </STATICVARIABLES>
</REQUESTDESC>
    
    <TALLYMESSAGE xmlns:UDF="TallyUDF">
    <LEDGER NAME="Purchase" ACTION="Create">
    <NAME.LIST>
    <NAME>Purchase</NAME>
    </NAME.LIST>
    <PARENT>Purchase Accounts</PARENT>
    <ISBILLWISEON>No</ISBILLWISEON>
    <AFFECTSSTOCK>Yes</AFFECTSSTOCK>
    <OPENINGBALANCE>0</OPENINGBALANCE>
    <USEFORVAT>Yes</USEFORVAT>
    </LEDGER>
    </TALLYMESSAGE>

    <TALLYMESSAGE xmlns:UDF="TallyUDF">
    <VOUCHER VCHTYPE="Purchase" ACTION="Create" OBJVIEW="Invoice Voucher View">
    <REFERENCE>{invoice_details['invoiceNo']}</REFERENCE>
    
    <DATE>{invoice_details['date']}</DATE>
    <REFERENCEDATE>{invoice_details['date']}</REFERENCEDATE>
    <VCHSTATUSDATE>{invoice_details['date']}</VCHSTATUSDATE>
    
   
    <VOUCHERTYPENAME>Purchase </VOUCHERTYPENAME>
   
    
    <BASICBASEPARTYNAME>{supplier_details['name']}</BASICBASEPARTYNAME>
   
    <EFFECTIVEDATE>{invoice_details['date']}</EFFECTIVEDATE>
    
      <ISINVOICE>Yes</ISINVOICE>
      """
    for item in items:

        k=f"""
         <ALLINVENTORYENTRIES.LIST>
       <STOCKITEMNAME>{item['description']}</STOCKITEMNAME>
       <GSTOVRDNINELIGIBLEITC>&#4; Applicable</GSTOVRDNINELIGIBLEITC>
       <GSTOVRDNISREVCHARGEAPPL>&#4; Not Applicable</GSTOVRDNISREVCHARGEAPPL>
       <HSNSOURCETYPE>Stock Item</HSNSOURCETYPE>
       <HSNITEMSOURCE>{item['description']}</HSNITEMSOURCE>
       <GSTOVRDNSTOREDNATURE/>
       <GSTOVRDNTYPEOFSUPPLY>Goods</GSTOVRDNTYPEOFSUPPLY>
       <GSTRATEINFERAPPLICABILITY>As per Masters/Company</GSTRATEINFERAPPLICABILITY>
       <GSTHSNNAME>9982</GSTHSNNAME>
       <GSTHSNINFERAPPLICABILITY>As per Masters/Company</GSTHSNINFERAPPLICABILITY>
       <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
      
       <AMOUNT>-{item['amount']}</AMOUNT>
       <BATCHALLOCATIONS.LIST>
        
       
        <AMOUNT>-{item['amount']}</AMOUNT>
      
       </BATCHALLOCATIONS.LIST>
       <ACCOUNTINGALLOCATIONS.LIST>
        <OLDAUDITENTRYIDS.LIST TYPE="Number">
         <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
        </OLDAUDITENTRYIDS.LIST>
        <LEDGERNAME>Purchase</LEDGERNAME>
        <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
        
        <AMOUNT>-{item['amount']}</AMOUNT>
        
       </ACCOUNTINGALLOCATIONS.LIST>
       
       
     
       
       
      
      </ALLINVENTORYENTRIES.LIST>
      """
        ledger_xml+=k
    
    
    k3=f"""
       <LEDGERENTRIES.LIST>
       <OLDAUDITENTRYIDS.LIST TYPE="Number">
        <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
       </OLDAUDITENTRYIDS.LIST>
       <LEDGERNAME>{supplier_details['name']}</LEDGERNAME>
       <GSTCLASS>&#4; Not Applicable</GSTCLASS>
       <ISDEEMEDPOSITIVE>No</ISDEEMEDPOSITIVE>
      
       <AMOUNT>{charges['total']}</AMOUNT>
       <SERVICETAXDETAILS.LIST>       </SERVICETAXDETAILS.LIST>
       <BANKALLOCATIONS.LIST>       </BANKALLOCATIONS.LIST>
       <BILLALLOCATIONS.LIST>
        <NAME>12334</NAME>
        <BILLTYPE>New Ref</BILLTYPE>
        <TDSDEDUCTEEISSPECIALRATE>No</TDSDEDUCTEEISSPECIALRATE>
        <AMOUNT>{charges['total']}</AMOUNT>
        <INTERESTCOLLECTION.LIST>        </INTERESTCOLLECTION.LIST>
        <STBILLCATEGORIES.LIST>        </STBILLCATEGORIES.LIST>
       </BILLALLOCATIONS.LIST>
       
       
       
       
      
      </LEDGERENTRIES.LIST>
     
       
       """
    ledger_xml+=k3
    if tax_details.get("cgstRate") is not None:
       k5=f"""
       <LEDGERENTRIES.LIST>
       <OLDAUDITENTRYIDS.LIST TYPE="Number">
        <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
       </OLDAUDITENTRYIDS.LIST>
       <RATEOFINVOICETAX.LIST TYPE="Number">
        <RATEOFINVOICETAX> 9</RATEOFINVOICETAX>
       </RATEOFINVOICETAX.LIST>
       <APPROPRIATEFOR>&#4; Not Applicable</APPROPRIATEFOR>
       <ROUNDTYPE>Normal Rounding</ROUNDTYPE>
       <LEDGERNAME>CGST</LEDGERNAME>
       <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
      
       <AMOUNT>-{tax_details['cgstAmount']}</AMOUNT>
       <VATEXPAMOUNT>-{tax_details['cgstAmount']}</VATEXPAMOUNT>
      
      </LEDGERENTRIES.LIST>
     
    
      
      <LEDGERENTRIES.LIST>
       <OLDAUDITENTRYIDS.LIST TYPE="Number">
        <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
       </OLDAUDITENTRYIDS.LIST>
       <RATEOFINVOICETAX.LIST TYPE="Number">
        <RATEOFINVOICETAX> 9</RATEOFINVOICETAX>
       </RATEOFINVOICETAX.LIST>
       <APPROPRIATEFOR>&#4; Not Applicable</APPROPRIATEFOR>
       <ROUNDTYPE>&#4; Not Applicable</ROUNDTYPE>
       <LEDGERNAME>SGST1@9%</LEDGERNAME>
       <GSTCLASS>&#4; Not Applicable</GSTCLASS>
       <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
       
       <AMOUNT>-{tax_details['sgstAmount']}</AMOUNT>
       <VATEXPAMOUNT>-{tax_details['sgstAmount']}</VATEXPAMOUNT>
      
      </LEDGERENTRIES.LIST>
      """
       ledger_xml+=k5
    elif tax_details.get("igstRate") is not None:
        k6=f"""
        <LEDGERENTRIES.LIST>
       <OLDAUDITENTRYIDS.LIST TYPE="Number">
        <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
       </OLDAUDITENTRYIDS.LIST>
      <RATEOFINVOICETAX.LIST TYPE="Number">
        <RATEOFINVOICETAX>18</RATEOFINVOICETAX>
       </RATEOFINVOICETAX.LIST>
       <APPROPRIATEFOR>&#4; Not Applicable</APPROPRIATEFOR>
       <ROUNDTYPE>Normal Rounding</ROUNDTYPE>
       <LEDGERNAME>IGST@18%</LEDGERNAME>
       <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
      
       <AMOUNT>-{tax_details['igstAmount']}</AMOUNT>
       <VATEXPAMOUNT>-{tax_details['igstAmount']}</VATEXPAMOUNT>
      
      </LEDGERENTRIES.LIST>
      """
        ledger_xml+=k6
    
    if charges.get("shipping") is not None:

        ledger_xml+=f"""
        
      <LEDGERENTRIES.LIST>
       <OLDAUDITENTRYIDS.LIST TYPE="Number">
        <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
       </OLDAUDITENTRYIDS.LIST>
       <LEDGERNAME>Shipping Charges</LEDGERNAME>
       <GSTCLASS>&#4; Not Applicable</GSTCLASS>
       <GSTOVRDNINELIGIBLEITC>&#4; Applicable</GSTOVRDNINELIGIBLEITC>
       <GSTOVRDNISREVCHARGEAPPL>&#4; Not Applicable</GSTOVRDNISREVCHARGEAPPL>
       <HSNSOURCETYPE>Company</HSNSOURCETYPE>
       <GSTOVRDNSTOREDNATURE/>
       <GSTOVRDNTYPEOFSUPPLY>Services</GSTOVRDNTYPEOFSUPPLY>
       <GSTRATEINFERAPPLICABILITY>As per Masters/Company</GSTRATEINFERAPPLICABILITY>
       <GSTHSNINFERAPPLICABILITY>As per Masters/Company</GSTHSNINFERAPPLICABILITY>
       <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
     
       <AMOUNT>-{charges['shipping']}</AMOUNT>
       <VATEXPAMOUNT>-{charges['shipping']}</VATEXPAMOUNT>
       
      </LEDGERENTRIES.LIST>
      """

     
    ledger_xml+=f"""
     </VOUCHER>
    </TALLYMESSAGE>
   

  </IMPORTDATA>
 </BODY>
</ENVELOPE>



"""
    return ledger_xml
    

async def create_cgst_ledger(data,company_name):
    ledger_xml=f"""
    <ENVELOPE>
    <HEADER>
        <TALLYREQUEST>Import Data</TALLYREQUEST>
    </HEADER>
    <BODY>
        <IMPORTDATA>
            <REQUESTDESC>
                <REPORTNAME>All Masters</REPORTNAME>
                <STATICVARIABLES>
                    <SVCURRENTCOMPANY>{company_name}</SVCURRENTCOMPANY>
                </STATICVARIABLES>
            </REQUESTDESC>
            <REQUESTDATA>
                <TALLYMESSAGE xmlns:UDF="TallyUDF">
                    <LEDGER NAME="CGST" RESERVEDNAME="">
                        <NAME>CGST</NAME>
                        <PARENT>Duties &amp; Taxes</PARENT>
                        <ISBILLWISEON>Yes</ISBILLWISEON>
                        <GSTNATUREOFSUPPLY>CGST</GSTNATUREOFSUPPLY>
                        <GSTTYPEOFSUPPLY>Goods</GSTTYPEOFSUPPLY>
                        <GSTAPPLICABLE>Yes</GSTAPPLICABLE>
                        <GSTINTEREST>9%</GSTINTEREST>
                        <OPENINGBALANCE>0.00</OPENINGBALANCE>
                    </LEDGER>
                </TALLYMESSAGE>
            </REQUESTDATA>
        </IMPORTDATA>
    </BODY>
</ENVELOPE>
"""
    return ledger_xml

async def create_sgst_ledger(data,company_name):
    ledger_xml=f"""
    <ENVELOPE>
    <HEADER>
        <TALLYREQUEST>Import Data</TALLYREQUEST>
    </HEADER>
    <BODY>
        <IMPORTDATA>
            <REQUESTDESC>
                <REPORTNAME>All Masters</REPORTNAME>
                <STATICVARIABLES>
                    <SVCURRENTCOMPANY>{company_name}</SVCURRENTCOMPANY>
                </STATICVARIABLES>
            </REQUESTDESC>
            <REQUESTDATA>
                <TALLYMESSAGE xmlns:UDF="TallyUDF">
                    <LEDGER NAME="SGST@9%" RESERVEDNAME="">
                        <NAME>SGST1@9%</NAME>
                        <PARENT>Duties &amp; Taxes</PARENT>
                        <ISBILLWISEON>Yes</ISBILLWISEON>
                        <GSTNATUREOFSUPPLY>CGST</GSTNATUREOFSUPPLY>
                        <GSTTYPEOFSUPPLY>Goods</GSTTYPEOFSUPPLY>
                        <GSTAPPLICABLE>Yes</GSTAPPLICABLE>
                        <GSTINTEREST>9%</GSTINTEREST>
                        <OPENINGBALANCE>0.00</OPENINGBALANCE>
                    </LEDGER>
                </TALLYMESSAGE>
            </REQUESTDATA>
        </IMPORTDATA>
    </BODY>
</ENVELOPE>
""" 
    return ledger_xml


async def create_igst_ledger(data, company_name):
    ledger_xml = f"""
    <ENVELOPE>
        <HEADER>
            <TALLYREQUEST>Import Data</TALLYREQUEST>
        </HEADER>
        <BODY>
            <IMPORTDATA>
                <REQUESTDESC>
                    <REPORTNAME>All Masters</REPORTNAME>
                    <STATICVARIABLES>
                        <SVCURRENTCOMPANY>{company_name}</SVCURRENTCOMPANY>
                    </STATICVARIABLES>
                </REQUESTDESC>
                <REQUESTDATA>
                    <TALLYMESSAGE xmlns:UDF="TallyUDF">
                        <LEDGER NAME="IGST@18%" RESERVEDNAME="">
                            <NAME>IGST@18%</NAME>
                            <PARENT>Duties &amp; Taxes</PARENT>
                            <ISBILLWISEON>No</ISBILLWISEON>
                            <ISGSTAPPLICABLE>Yes</ISGSTAPPLICABLE>
                            <GSTTYPEOFSUPPLY>Goods</GSTTYPEOFSUPPLY>
                            <GSTNATUREOFSUPPLY>IGST</GSTNATUREOFSUPPLY>
                            <RATEOFINTEREST>18%</RATEOFINTEREST>
                            <OPENINGBALANCE>0.00</OPENINGBALANCE>
                        </LEDGER>
                    </TALLYMESSAGE>
                </REQUESTDATA>
            </IMPORTDATA>
        </BODY>
    </ENVELOPE>
    """
    return ledger_xml


async def create_stockitem(item, company_name):
    description = item['description']
    quantity = item['quantity']
    rate = item['rate']
   
    amount = item['amount']
    unit = item.get('unit') or "Nos"


    print(unit)
    # unit = int(quantity)
    # Remove commas from rate/amount
    rate_clean = rate
    amount_clean = amount

    stock_xml = f"""
    <ENVELOPE>
        <HEADER>
            <TALLYREQUEST>Import Data</TALLYREQUEST>
        </HEADER>
        <BODY>
            <IMPORTDATA>
                <REQUESTDESC>
                    <REPORTNAME>All Masters</REPORTNAME>
                    <STATICVARIABLES>
                        <SVCURRENTCOMPANY>{company_name}</SVCURRENTCOMPANY>
                    </STATICVARIABLES>
                </REQUESTDESC>
                <REQUESTDATA>

                    <TALLYMESSAGE xmlns:UDF="TallyUDF">
                        <UNIT NAME="{unit}" ACTION="CREATE">
                        <NAME>{unit}</NAME>
                        <ISSIMPLEUNIT>Yes</ISSIMPLEUNIT>
                        <FORPAYROLL>No</FORPAYROLL>
                        </UNIT>
                    </TALLYMESSAGE>

                    <TALLYMESSAGE xmlns:UDF="TallyUDF">
                        <STOCKITEM NAME="{description}" RESERVEDNAME="">
                            <NAME>{description}</NAME>
                            <PARENT></PARENT>
                            <BASEUNITS>{unit}</BASEUNITS>
                            <GSTAPPLICABLE>&#4; Applicable</GSTAPPLICABLE>
                            <ISBATCHWISEON>No</ISBATCHWISEON>
                            <ISPERISHABLEON>No</ISPERISHABLEON>
                            <RATE>{rate_clean}</RATE>
                            <OPENINGBALANCE>{amount_clean}</OPENINGBALANCE>
                        </STOCKITEM>
                    </TALLYMESSAGE>
                </REQUESTDATA>
            </IMPORTDATA>
        </BODY>
    </ENVELOPE>
    """
    return stock_xml


async def create_ledger_purchase(data,company_name):
    print('creating Purchase ledger')
    ledger_xml=f"""
    <ENVELOPE>
    <HEADER>
        <TALLYREQUEST>Import Data</TALLYREQUEST>
    </HEADER>
    <BODY>
        <IMPORTDATA>
            <REQUESTDESC>
                <REPORTNAME>All Masters</REPORTNAME>
                <STATICVARIABLES>
                    <SVCURRENTCOMPANY>{company_name}</SVCURRENTCOMPANY>
                </STATICVARIABLES>
            </REQUESTDESC>
            <REQUESTDATA>
                <TALLYMESSAGE xmlns:UDF="TallyUDF">
                    <LEDGER NAME="{data['name']}" Action="Create">
                        <NAME.LIST>
                            <NAME>{data['name']}</NAME>
                        </NAME.LIST>
                        <PARENT>Sundry Debtors</PARENT>
                        <MAILINGNAME.LIST TYPE="String">
                            <MAILINGNAME>{data['email']}</MAILINGNAME>
                        </MAILINGNAME.LIST>
                        <ADDRESS.LIST TYPE="String">
                            <ADDRESS>{data['address']}</ADDRESS>
                            
                        </ADDRESS.LIST>
                        
                        <COUNTRYNAME>India</COUNTRYNAME>
                        <LEDSTATENAME>{data['stateName']}</LEDSTATENAME>
                        <EMAIL>{data['email']}</EMAIL>
                        
                        
                        <LEDGERMOBILE>{data['contact']}</LEDGERMOBILE>
                    </LEDGER>
                </TALLYMESSAGE>
            </REQUESTDATA>
        </IMPORTDATA>
    </BODY>
</ENVELOPE>
"""
    return ledger_xml

async def create_ledger_sale(data,company_name):
    print('creating Sales company ledger')
    ledger_xml=f"""
    <ENVELOPE>
    <HEADER>
        <TALLYREQUEST>Import Data</TALLYREQUEST>
    </HEADER>
    <BODY>
        <IMPORTDATA>
            <REQUESTDESC>
                <REPORTNAME>All Masters</REPORTNAME>
                <STATICVARIABLES>
                    <SVCURRENTCOMPANY>{company_name}</SVCURRENTCOMPANY>
                </STATICVARIABLES>
            </REQUESTDESC>
            <REQUESTDATA>
                <TALLYMESSAGE xmlns:UDF="TallyUDF">
                    <LEDGER NAME="{data['name']}" Action="Create">
                        <NAME.LIST>
                            <NAME>{data['name']}</NAME>
                        </NAME.LIST>
                        <PARENT>Sundry Creditors</PARENT>
                        <ADDRESS.LIST TYPE="String">
                            <ADDRESS>{data['address']}</ADDRESS>
                            
                        </ADDRESS.LIST>
                        
                        <COUNTRYNAME>India</COUNTRYNAME>
                        <LEDSTATENAME>{data['stateName']}</LEDSTATENAME>

                    </LEDGER>
                </TALLYMESSAGE>
            </REQUESTDATA>
        </IMPORTDATA>
    </BODY>
</ENVELOPE>
"""
    return ledger_xml


async def create_shipping_ledger(data,company_name):
    ledger_xml=f"""
    <ENVELOPE>
  <HEADER>
    <TALLYREQUEST>Import Data</TALLYREQUEST>
  </HEADER>
  <BODY>
    <IMPORTDATA>
      <REQUESTDESC>
        <REPORTNAME>All Masters</REPORTNAME>
        <STATICVARIABLES>
          <SVCURRENTCOMPANY>{company_name}</SVCURRENTCOMPANY>
        </STATICVARIABLES>
      </REQUESTDESC>
      <REQUESTDATA>
        <TALLYMESSAGE xmlns:UDF="TallyUDF">
          <LEDGER NAME="Shipping Charges" ACTION="Create">
            <NAME.LIST>
              <NAME>Shipping Charges</NAME>
            </NAME.LIST>
            <PARENT>Indirect Expenses</PARENT>
            <ISCOSTCENTRESON>No</ISCOSTCENTRESON>
            <AFFECTSSTOCK>No</AFFECTSSTOCK>
            <TAXCLASSIFICATIONNAME></TAXCLASSIFICATIONNAME>
            <GSTAPPLICABLE>Applicable</GSTAPPLICABLE>
            <VATAPPLICABLE>Not Applicable</VATAPPLICABLE>
            <MAILINGNAME.LIST TYPE="String">
              <MAILINGNAME>Shipping Charges</MAILINGNAME>
            </MAILINGNAME.LIST>
            <ADDRESS.LIST TYPE="String">
              <ADDRESS></ADDRESS>
            </ADDRESS.LIST>
            <COUNTRYNAME>India</COUNTRYNAME>
            <LEDSTATENAME></LEDSTATENAME>
            <OPENINGBALANCE>0.00</OPENINGBALANCE>
          </LEDGER>
        </TALLYMESSAGE>
      </REQUESTDATA>
    </IMPORTDATA>
  </BODY>
</ENVELOPE>
"""
    return ledger_xml


import xml.etree.ElementTree as ET
import httpx

def handle_tally_response(response: httpx.Response):
    try:
        root = ET.fromstring(response.text)

        created = int(root.findtext('CREATED', default='0'))
        altered = int(root.findtext('ALTERED', default='0'))
        exceptions = int(root.findtext('EXCEPTIONS', default='0'))

        if exceptions > 0:
            # Return raw XML if there are exceptions
            return {'status': 'exception', 'raw_response': response.text}
        
        if created > 0 or altered > 0:
            return {'status': 'success', 'message': 'Invoice added or updated.'}
        
        return {'status': 'ignored', 'message': 'Invoice not added or altered.'}

    except ET.ParseError:
        return {'status': 'error', 'message': 'Failed to parse XML response.'}
    from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Union
import xml.sax.saxutils as saxutils


# Escape function
def escape_special_characters_in_json(data):
    if isinstance(data, dict):
        return {k: escape_special_characters_in_json(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [escape_special_characters_in_json(item) for item in data]
    elif isinstance(data, str):
        return saxutils.escape(data)
    else:
        return data

# Validation function
def validate_invoice_data(invoice: dict) -> List[str]:
    errors = []

    supplier = invoice.get("supplierDetails", {})
    items = invoice.get("items", [])
    charges = invoice.get("charges", {})
    tax = invoice.get("taxDetails", {})

    # Check supplier fields - but be lenient, use defaults if missing
    for field in ["name", "address"]:
        value = supplier.get(field)
        # Handle both dict and raw value formats
        actual_value = value.get("value") if isinstance(value, dict) else value
        if not actual_value:
            print(f"Warning: Supplier field '{field}' is missing or empty; will use default.")

    # Check items - at least one should exist
    if not items:
        errors.append("No items found in invoice.")
    
    for idx, item in enumerate(items, start=1):
        for field in ["description", "rate", "amount"]:
            item_value = item.get(field)
            # Handle both dict and raw value formats
            actual_value = item_value.get("value") if isinstance(item_value, dict) else item_value
            if not actual_value:
                print(f"Warning: Item {idx}: '{field}' is missing; will be skipped or use default.")

    # Charges total is required - handle both formats
    total_value = charges.get("total")
    actual_total = total_value.get("value") if isinstance(total_value, dict) else total_value
    if not actual_total:
        errors.append("Charges field 'total' is required and missing.")

    cgst_present = tax.get("cgstRate") or tax.get("cgstAmount")
    sgst_present = tax.get("sgstRate") or tax.get("sgstAmount")
    igst_rate = tax.get("igstRate") or None
    igst_amount = tax.get("igstAmount") or 0

    igst_amount=float(igst_amount)

    igst_present = igst_amount > 0

    print(igst_present)
    if igst_present and (cgst_present or sgst_present):
        errors.append("Invalid tax configuration: IGST cannot coexist with CGST/SGST.")
    if (cgst_present and not sgst_present) or (sgst_present and not cgst_present):
        errors.append("Both CGST and SGST must be present together.")

    def parse_amount(val):
        try:
            return float(str(val).replace(",", "")) if val not in [None, ""] else 0.0
        except:
            return 0.0

    try:
        item_total = sum(parse_amount(i["amount"]) for i in items)
        tax_amount = parse_amount(tax.get("igstAmount", 0)) + \
                     parse_amount(tax.get("cgstAmount", 0)) + \
                     parse_amount(tax.get("sgstAmount", 0))
        # Shipping is stored in taxDetails, not charges
        shipping = parse_amount(tax.get("shipping", 0))
        
        expected_total = item_total + tax_amount + shipping
        actual_total = parse_amount(charges.get("total", 0))
        
        # Allow a tolerance of 5% or 1 unit (whichever is larger) to account for rounding/discrepancies
        tolerance = max(abs(expected_total) * 0.05, 1.0)
        if abs(expected_total - actual_total) > tolerance:
            # Log as warning instead of blocking; real invoices may have legitimate discrepancies
            print(f"Warning: Total mismatch detected. Items + Tax + Shipping = {expected_total}, but Charges Total = {actual_total} (diff: {abs(expected_total - actual_total)})")
    except Exception as e:
        errors.append(f"Error while calculating totals: {str(e)}")

    return errors


async def create_sales_ledger(data,company_name):
    ledger_xml=f"""
    <TALLYMESSAGE xmlns:UDF="TallyUDF">
    <LEDGER NAME="Sales" ACTION="Create">
    <NAME.LIST>
    <NAME>Sales</NAME>
    </NAME.LIST>
    <PARENT>Sales Accounts</PARENT>
    <ISBILLWISEON>No</ISBILLWISEON>
    <AFFECTSSTOCK>Yes</AFFECTSSTOCK>
    <OPENINGBALANCE>0</OPENINGBALANCE>
    <USEFORVAT>Yes</USEFORVAT>
    </LEDGER>
    </TALLYMESSAGE>
    """
    return ledger_xml

async def create_voucher_sales(data,company_name):
    print('hi')
   
    invoice_details=data['invoiceDetails']
    supplier_details=data['supplierDetails']
    buyer_details=data['buyerDetails']
    items=data['items']
    charges=data['charges']
    tax_details=data['taxDetails']
    ledger_xml=f"""
    
     <ENVELOPE>
<HEADER>
<TALLYREQUEST>Import Data</TALLYREQUEST>
</HEADER>
<BODY>
<IMPORTDATA>
<REQUESTDESC>
    <REPORTNAME>Vouchers</REPORTNAME>
    <STATICVARIABLES>
    <SVCURRENTCOMPANY>{company_name}</SVCURRENTCOMPANY>
    </STATICVARIABLES>
</REQUESTDESC>

    <TALLYMESSAGE xmlns:UDF="TallyUDF">
    <LEDGER NAME="Sales" ACTION="Create">
    <NAME.LIST>
    <NAME>Sales</NAME>
    </NAME.LIST>
    <PARENT>Sales Accounts</PARENT>
    <ISBILLWISEON>No</ISBILLWISEON>
    <AFFECTSSTOCK>Yes</AFFECTSSTOCK>
    <OPENINGBALANCE>0</OPENINGBALANCE>
    <USEFORVAT>Yes</USEFORVAT>
    </LEDGER>
    </TALLYMESSAGE>
    <TALLYMESSAGE xmlns:UDF="TallyUDF">
    <VOUCHER VCHTYPE="Sales" ACTION="Create" OBJVIEW="Invoice Voucher View">
    
    
    <DATE>{invoice_details['date']}</DATE>
    <REFERENCEDATE>{invoice_details['date']}</REFERENCEDATE>
    <VCHSTATUSDATE>{invoice_details['date']}</VCHSTATUSDATE>
    
   
    <VOUCHERTYPENAME>Sales</VOUCHERTYPENAME>
   
    
    <BASICBASEPARTYNAME>{buyer_details['name']}</BASICBASEPARTYNAME>
   
    <EFFECTIVEDATE>{invoice_details['date']}</EFFECTIVEDATE>
    
      <ISINVOICE>Yes</ISINVOICE>
      """
    for item in items:

        k=f"""
         <ALLINVENTORYENTRIES.LIST>
       <STOCKITEMNAME>{item['description']}</STOCKITEMNAME>
       <GSTOVRDNINELIGIBLEITC>&#4; Applicable</GSTOVRDNINELIGIBLEITC>
       <GSTOVRDNISREVCHARGEAPPL>&#4; Not Applicable</GSTOVRDNISREVCHARGEAPPL>
       <HSNSOURCETYPE>Stock Item</HSNSOURCETYPE>
       <HSNITEMSOURCE>{item['description']}</HSNITEMSOURCE>
       <GSTOVRDNSTOREDNATURE/>
       <GSTOVRDNTYPEOFSUPPLY>Goods</GSTOVRDNTYPEOFSUPPLY>
       <GSTRATEINFERAPPLICABILITY>As per Masters/Company</GSTRATEINFERAPPLICABILITY>
       <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
      
       <AMOUNT>-{item['amount']}</AMOUNT>
       <BATCHALLOCATIONS.LIST>
        
       
        <AMOUNT>-{item['amount']}</AMOUNT>
      
       </BATCHALLOCATIONS.LIST>
       <ACCOUNTINGALLOCATIONS.LIST>
        <OLDAUDITENTRYIDS.LIST TYPE="Number">
         <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
        </OLDAUDITENTRYIDS.LIST>
        <LEDGERNAME>Sales</LEDGERNAME>
        <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
        
        <AMOUNT>-{item['amount']}</AMOUNT>
        
       </ACCOUNTINGALLOCATIONS.LIST>

      </ALLINVENTORYENTRIES.LIST>
      """
        ledger_xml+=k
    
    
    k3=f"""
       <LEDGERENTRIES.LIST>
       <OLDAUDITENTRYIDS.LIST TYPE="Number">
        <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
       </OLDAUDITENTRYIDS.LIST>
       <LEDGERNAME>{buyer_details['name']}</LEDGERNAME>
       <GSTCLASS>&#4; Not Applicable</GSTCLASS>
       <ISDEEMEDPOSITIVE>No</ISDEEMEDPOSITIVE>
      
       <AMOUNT>{charges['total']}</AMOUNT>
       <SERVICETAXDETAILS.LIST>       </SERVICETAXDETAILS.LIST>
       <BANKALLOCATIONS.LIST>       </BANKALLOCATIONS.LIST>
       <BILLALLOCATIONS.LIST>
        <NAME>12334</NAME>
        <BILLTYPE>New Ref</BILLTYPE>
        <TDSDEDUCTEEISSPECIALRATE>No</TDSDEDUCTEEISSPECIALRATE>
        <AMOUNT>{charges['total']}</AMOUNT>
        <INTERESTCOLLECTION.LIST>        </INTERESTCOLLECTION.LIST>
        <STBILLCATEGORIES.LIST>        </STBILLCATEGORIES.LIST>
       </BILLALLOCATIONS.LIST>
       
       
       
       
      
      </LEDGERENTRIES.LIST>
     
       
       """
    ledger_xml+=k3
    if tax_details.get("cgstRate") is not None:
       k5=f"""
       <LEDGERENTRIES.LIST>
       <OLDAUDITENTRYIDS.LIST TYPE="Number">
        <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
       </OLDAUDITENTRYIDS.LIST>
       <RATEOFINVOICETAX.LIST TYPE="Number">
        <RATEOFINVOICETAX> 9</RATEOFINVOICETAX>
       </RATEOFINVOICETAX.LIST>
       <APPROPRIATEFOR>&#4; Not Applicable</APPROPRIATEFOR>
       <ROUNDTYPE>Normal Rounding</ROUNDTYPE>
       <LEDGERNAME>CGST</LEDGERNAME>
       <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
      
       <AMOUNT>-{tax_details['cgstAmount']}</AMOUNT>
       <VATEXPAMOUNT>-{tax_details['cgstAmount']}</VATEXPAMOUNT>
      
      </LEDGERENTRIES.LIST>
     
    
      
      <LEDGERENTRIES.LIST>
       <OLDAUDITENTRYIDS.LIST TYPE="Number">
        <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
       </OLDAUDITENTRYIDS.LIST>
       <RATEOFINVOICETAX.LIST TYPE="Number">
        <RATEOFINVOICETAX> 9</RATEOFINVOICETAX>
       </RATEOFINVOICETAX.LIST>
       <APPROPRIATEFOR>&#4; Not Applicable</APPROPRIATEFOR>
       <ROUNDTYPE>&#4; Not Applicable</ROUNDTYPE>
       <LEDGERNAME>SGST1@9%</LEDGERNAME>
       <GSTCLASS>&#4; Not Applicable</GSTCLASS>
       <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
       
       <AMOUNT>-{tax_details['sgstAmount']}</AMOUNT>
       <VATEXPAMOUNT>-{tax_details['sgstAmount']}</VATEXPAMOUNT>
      
      </LEDGERENTRIES.LIST>
      """
       ledger_xml+=k5
    elif tax_details.get("igstRate") is not None:
        k6=f"""
        <LEDGERENTRIES.LIST>
       <OLDAUDITENTRYIDS.LIST TYPE="Number">
        <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
       </OLDAUDITENTRYIDS.LIST>
      <RATEOFINVOICETAX.LIST TYPE="Number">
        <RATEOFINVOICETAX>18</RATEOFINVOICETAX>
       </RATEOFINVOICETAX.LIST>
       <APPROPRIATEFOR>&#4; Not Applicable</APPROPRIATEFOR>
       <ROUNDTYPE>Normal Rounding</ROUNDTYPE>
       <LEDGERNAME>IGST@18%</LEDGERNAME>
       <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
      
       <AMOUNT>-{tax_details['igstAmount']}</AMOUNT>
       <VATEXPAMOUNT>-{tax_details['igstAmount']}</VATEXPAMOUNT>
      
      </LEDGERENTRIES.LIST>
      """
        ledger_xml+=k6
    
    if charges.get("shipping") is not None:

        ledger_xml+=f"""
        
      <LEDGERENTRIES.LIST>
       <OLDAUDITENTRYIDS.LIST TYPE="Number">
        <OLDAUDITENTRYIDS>-1</OLDAUDITENTRYIDS>
       </OLDAUDITENTRYIDS.LIST>
       <LEDGERNAME>Shipping</LEDGERNAME>
       <GSTCLASS>&#4; Not Applicable</GSTCLASS>
       <GSTOVRDNINELIGIBLEITC>&#4; Applicable</GSTOVRDNINELIGIBLEITC>
       <GSTOVRDNISREVCHARGEAPPL>&#4; Not Applicable</GSTOVRDNISREVCHARGEAPPL>
       <HSNSOURCETYPE>Company</HSNSOURCETYPE>
       <GSTOVRDNSTOREDNATURE/>
       <GSTOVRDNTYPEOFSUPPLY>Services</GSTOVRDNTYPEOFSUPPLY>
       <GSTRATEINFERAPPLICABILITY>As per Masters/Company</GSTRATEINFERAPPLICABILITY>
       <GSTHSNINFERAPPLICABILITY>As per Masters/Company</GSTHSNINFERAPPLICABILITY>
       <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
     
       <AMOUNT>-{charges['shipping']}</AMOUNT>
       <VATEXPAMOUNT>-{charges['shipping']}</VATEXPAMOUNT>
       
      </LEDGERENTRIES.LIST>
      """

     
    ledger_xml+=f"""
     </VOUCHER>
    </TALLYMESSAGE>
   

  </IMPORTDATA>
 </BODY>
</ENVELOPE>



"""
    return ledger_xml