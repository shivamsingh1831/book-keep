# app/crud/invoice.py

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload
from app.models.invoices import (Invoice, InvoiceMedia,SupplierDetail,FieldDetail,BuyerDetail,CompanyBankDetail,
                                 ConsigneeDetail,ItemDetail,TaxDetail,ChargeDetail,FieldIntegerDetail,DeletedFile,CurrencyDetail)
from fastapi import HTTPException,Query,status
from fastapi.responses import JSONResponse
import decimal
from app.utils.file_operations import clean_filename

from datetime import datetime
# import num2words
# from fastapi.status import status
from sqlalchemy.orm import aliased
from sqlalchemy.orm import selectinload  

from sqlalchemy import delete,update
from sqlalchemy import select, func, desc, asc, or_
from sqlalchemy.dialects import mysql
from app.constants import FILE_TYPES
from typing import Optional,Union
from sqlalchemy.orm import aliased
from app.core.config import settings
from ..constants import REGEX_PATTERNS, REQUIRED_FIELDS, VALUE_TYPE, REGEX_IGNORE_FIELDS
from ..messages import message
from app.crud.user import UserCRUD
import re
class InvoiceCRUD:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.integer_fields = [
            "subtotal",
            "shipping",
            "total",
            "taxableValue",
            "cgstAmount",
            "sgstAmount",
            "igstAmount",
            "vatAmount",
            "totalTaxAmount",
            "rate",
            "roundoff",
            "additionalCharges",
            "amount",
            "serviceCharges",
            "exciseCharges"
        ]
        self.converted_keyword={
            "totalSgstAmount":"sgstAmount",
            "totalCgstAmount":"cgstAmount",
            "totalIgstAmount":"igstAmount",
            "totalVatAmount":"vatAmount",
            
            
        }

    @staticmethod
    def _normalize_date_string(value: str | None) -> str | None:
        """Normalize date strings to DD/MM/YYYY when possible."""
        if not value:
            return None
        s = str(value).strip()
        date_formats = [
            # 4-digit year
            "%d/%m/%Y",
            "%d-%m-%Y",
            "%Y-%m-%d",
            "%Y/%m/%d",
            "%m/%d/%Y",
            "%d %b %Y",
            "%d %B %Y",
            "%B %d, %Y",
            "%b %d, %Y",
            "%B %d %Y",
            "%b %d %Y",
            "%d %B, %Y",
            "%d %b, %Y",
            "%d.%m.%Y",
            # 2-digit year
            "%d/%m/%y",
            "%d-%m-%y",
            "%m/%d/%y",
            "%m-%d-%y",
            "%y-%m-%d",
            "%y/%m/%d",
            "%d %b %y",
            "%d %B %y",
            "%B %d %y",
            "%b %d %y",
            "%B %d, %y",
            "%b %d, %y",
            "%d.%m.%y",
            "%d-%b-%y",
            "%d/%b/%y",
            "%d-%B-%y",
            "%d/%B/%y",
        ]
        for fmt in date_formats:
            try:
                dt = datetime.strptime(s, fmt)
                return dt.strftime("%d/%m/%Y")
            except Exception:
                continue
        # Try common numeric patterns after normalizing separators
        m = re.search(r"(\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4})", s)
        if m:
            candidate = m.group(1).replace("-", "/").replace(".", "/")
            for fmt in ["%d/%m/%Y", "%Y/%m/%d", "%m/%d/%Y", "%d/%m/%y", "%m/%d/%y", "%y/%m/%d"]:
                try:
                    dt = datetime.strptime(candidate, fmt)
                    return dt.strftime("%d/%m/%Y")
                except Exception:
                    continue
        # Contiguous digits (e.g., YYYYMMDD or YYMMDD)
        m2 = re.search(r"(\d{2,4})(\d{2})(\d{2})", s)
        if m2:
            try:
                year = int(m2.group(1))
                if year < 100:
                    year = 2000 + year if year <= 68 else 1900 + year
                dt = datetime(year, int(m2.group(2)), int(m2.group(3)))
                return dt.strftime("%d/%m/%Y")
            except Exception:
                return None
        return None

        
    async def get_invoice_media_user(self,username:str):
        result=await self.session.execute(select(InvoiceMedia).where(InvoiceMedia.is_stored==1))
        return result.scalars().all()
    
    async def get_invoice_media_by_id(self, invoice_id: int):
        result = await self.session.execute(select(InvoiceMedia).where(InvoiceMedia.id == invoice_id))
        return result.scalar_one_or_none()
    async def get_invoice_by_uuid(self,uuid:str):
        result=await self.session.execute(select(Invoice).where(Invoice.session_id==uuid))
        return result.scalars().all()

    async def create_invoice_media(self, company,username:str,media_url: str, file_type: str):
        user_data=UserCRUD(self.session)
        print(username)
        user=await user_data.get_by_email(username)
        company_crud=UserCRUD(self.session)
        company_obj=await company_crud.get_by_name(company,user.id)
        print(user.id)
        if file_type==FILE_TYPES.IMAGE:
            new_media = InvoiceMedia(mediaUrl=media_url, type=file_type,user=user.id,user_company=company_obj.id)
        else:
            new_media=InvoiceMedia(fileUrl=media_url, type=file_type,user=user.id,user_company=company_obj.id)
        self.session.add(new_media)
        await self.session.commit()
        await self.session.refresh(new_media)
        return new_media
    
    async def delete_invoice_media(self, invoice_id: int | InvoiceMedia):
        if isinstance(invoice_id, InvoiceMedia):
            await self.session.delete(invoice_id)
            await self.session.commit()
            return True
        invoice_media = await self.get_invoice_media_by_id(invoice_id)
        if invoice_media:
            await self.session.delete(invoice_media)
            await self.session.commit()
            return True
        return False
    async def delete_field_detail(self,invoice_id:int):
        stmt=delete(FieldDetail).where(FieldDetail.invoicemedia_id==invoice_id)
        stm1=delete(FieldIntegerDetail).where(FieldIntegerDetail.invoicemedia_id==invoice_id)
        await self.session.execute(stmt)
        await self.session.execute(stm1)
        await self.session.commit()
        

    async def get_all_invoices(self, offset: int, limit: int):
        result = await self.session.execute(select(InvoiceMedia).offset(offset).limit(limit))
        return result.scalars().all()

    async def update_invoice_field(self, invoice_id: int, field: str, value: str):
        invoice_media = await self.get_invoice_media_by_id(invoice_id)
        if not invoice_media:
            return None
        setattr(invoice_media, field, value)
        self.session.add(invoice_media)
        await self.session.commit()
        await self.session.refresh(invoice_media)
        return invoice_media

    async def delete_invoice_data(self, invoice_id: int):
        invoice_media = await self.get_invoice_media_by_id(invoice_id)
        if invoice_media:
            result = await self.session.execute(select(Invoice).where(Invoice.invoiceMedia_id == invoice_id))

            invoices = result.scalars().all()
            for invoice in invoices:
                await self.session.delete(invoice)
            
            await self.session.delete(invoice_media)
            await self.session.commit()
            return True
        # delete(InvoiceMedia).where(InvoiceMedia.invoice == invoice_id)
        return False
    async def delete_invoice_data_not_media(self,invoice_id:int):
        
        result = await self.session.execute(
            select(Invoice).where(Invoice.invoiceMedia_id == invoice_id)
        )
        
        invoices = result.scalars().all()
        for invoice in invoices:
            await self.session.delete(invoice)
 
        await self.session.commit()
        return True
        

    async def approve_invoice(self, invoice_id: int, is_approved: bool,value:int):
        invoice_media = await self.get_invoice_media_by_id(invoice_id)
        if invoice_media:
            invoice_media.approved = is_approved
            invoice_media.is_stored=value
            self.session.add(invoice_media)
            await self.session.commit()
            await self.session.refresh(invoice_media)
            return invoice_media
        return None


    async def get_invoice_by_number_and_supplier(self,invoice:InvoiceMedia,invoice_number: str, supplier_name: str):
        invoice_no_field = aliased(FieldDetail)
        supplier_name_field = aliased(FieldDetail)
        supplier = aliased(SupplierDetail)
        media = aliased(InvoiceMedia)
        user=invoice.user
        user_company=invoice.user_company
        print('i am printing user')
        print(invoice.user)
        stmt = (
        select(Invoice)
        .join(invoice_no_field, Invoice.invoiceNo_id == invoice_no_field.id)
        .join(supplier, Invoice.supplierDetails_id == supplier.id)
        .join(supplier_name_field, supplier.name_id == supplier_name_field.id)
        .join(media, Invoice.invoiceMedia_id == media.id)
        .where(
            invoice_no_field.value == invoice_number,
            supplier_name_field.value == supplier_name,
            
            
        ).where( media.user == user).where(media.user_company == user_company)
    )

        result = await self.session.execute(stmt)
        invoices = result.scalars().first()
        # print('invoice media matched is')
        # print(invoices.invoiceMedia_id)
        return invoices is not None
 


    async  def create_field_detail_sync(self,media_instance:InvoiceMedia, data: dict | None) -> FieldDetail:
        if data is None:
            return FieldDetail(value=None, confidenceScore=0.0, approved=False,invoicemedia_id=media_instance.id)
        field= FieldDetail(
            value=data.get("value"),
            confidenceScore=data.get("confidenceScore", 0.0),
            approved=data.get("approved", False),
            invoicemedia_id=media_instance.id
        )
        self.session.add(field)
        await self.session.flush()
        return field
     # Adjust the import based on your project structure

    async def create_field_integer_detail_sync(self,media_instance:InvoiceMedia,data: dict | None) -> FieldIntegerDetail:
        if data is None:
            return FieldIntegerDetail(value=None, confidenceScore=0.0, approved=False,invoicemedia_id=media_instance.id)
        value = data.get("value")
        if value:
            value = str(value).replace(',', '')  # Remove commas
            value = float(value)
        field= FieldIntegerDetail(
            value=value,
            
            confidenceScore=data.get("confidenceScore", 0.0),
            approved=data.get("approved", False),
            invoicemedia_id=media_instance.id
        )
        self.session.add(field)
        await self.session.flush()
        return field


    async def store_data_from_json(self, invoice_data: dict, media_instance:InvoiceMedia,isApproved: bool=False):
        # STEP 1: Create FieldDetails (Invoice)
        try:
            print("invoice_data-----")
            print(invoice_data)
            media_instance.approved=isApproved
            inv_info = invoice_data["invoiceDetails"]
            for key in ("date", "ackDate"):
                if key in inv_info and isinstance(inv_info[key], dict):
                    normalized_date = self._normalize_date_string(inv_info[key].get("value"))
                    if normalized_date:
                        inv_info[key]["value"] = normalized_date
            invoice_fields = [await self.create_field_detail_sync(media_instance,inv_info[field]) for field in [
                "invoiceNo", "ewayBillNo", "date", "ackNo", "ackDate", "modeOfPayment"
            ]]
            self.session.add_all(invoice_fields)
            await self.session.flush()

            invoiceNo, ewayBillNo, date, ackNo, ackDate, modeOfPayment = invoice_fields

            # STEP 2: Supplier FieldDetails
            supplier_raw = invoice_data["supplierDetails"]
            supplier_fields = [await self.create_field_detail_sync(media_instance,supplier_raw[field]) for field in [
                "name", "address", "contact", "gstin","vatNo", "stateName", "code", "email", "companyPan"
            ]]
            self.session.add_all(supplier_fields)
            await self.session.flush()

            supplier = SupplierDetail(
                name_id=supplier_fields[0].id,
                address_id=supplier_fields[1].id,
                contact_id=supplier_fields[2].id,
                gstin_id=supplier_fields[3].id,
                vatNo_id=supplier_fields[4].id,
                stateName_id=supplier_fields[5].id,
                code_id=supplier_fields[6].id,
                email_id=supplier_fields[7].id,
                companyPan_id=supplier_fields[8].id
            )
            self.session.add(supplier)
            await self.session.flush()

            # STEP 3: Buyer
            buyer_raw = invoice_data["buyerDetails"]
            buyer_fields = [await self.create_field_detail_sync(media_instance,buyer_raw[field])  for field in [
                "name", "address", "gstin","vatNo", "stateName", "code"
            ]]
            self.session.add_all(buyer_fields)
            await self.session.flush()

            buyer = BuyerDetail(
                name_id=buyer_fields[0].id,
                address_id=buyer_fields[1].id,
                gstin_id=buyer_fields[2].id,
                stateName_id=buyer_fields[3].id,
                code_id=buyer_fields[4].id
            )
            self.session.add(buyer)
            await self.session.flush()

            # STEP 4: Consignee
            consignee_raw = invoice_data["consigneeDetails"]
            consignee_fields = [await self.create_field_detail_sync(media_instance,consignee_raw[field]) for field in [
                "name", "address", "gstin","vatNo", "stateName", "code"
            ]]
            self.session.add_all(consignee_fields)
            await self.session.flush()

            consignee = ConsigneeDetail(
                name_id=consignee_fields[0].id,
                address_id=consignee_fields[1].id,
                gstin_id=consignee_fields[2].id,
                stateName_id=consignee_fields[3].id,
                code_id=consignee_fields[4].id
            )
            self.session.add(consignee)
            await self.session.flush()

            # STEP 5: Charges
            try:
                charges_raw = invoice_data.get("charges") or {}
                # safe-check currency defaulting
                try:
                    cur_node = charges_raw.get('currency') if isinstance(charges_raw, dict) else None
                except Exception:
                    cur_node = None
                if cur_node and isinstance(cur_node, dict) and cur_node.get('value') is None and supplier_raw.get('gstin', {}).get('value') is not None:
                    cur_node['value'] = 'INR'

                charge_fields = []
                for field in ["subtotal", "total", "currency", 'baseCurrency', 'conversionRate']:
                    raw_data = charges_raw.get(field) if isinstance(charges_raw, dict) else None
                    if field in self.integer_fields:
                        charge_fields.append(await self.create_field_integer_detail_sync(media_instance, raw_data))
                        # Only attach currency if raw_data present and has non-zero confidence
                        if raw_data and raw_data.get('confidenceScore', 0) != 0:
                            currency_value = None
                            if isinstance(raw_data.get('currency'), dict):
                                currency_value = raw_data.get('currency', {}).get('value')
                            else:
                                currency_value = raw_data.get('currency')
                            if currency_value:
                                currency = CurrencyDetail(details_id=charge_fields[-1].id, currency=currency_value)
                                self.session.add(currency)
                                await self.session.flush()
                    else:
                        charge_fields.append(await self.create_field_detail_sync(media_instance, raw_data))

                self.session.add_all(charge_fields)
                await self.session.flush()
                # Ensure we have at least 5 entries
                while len(charge_fields) < 5:
                    fld = await self.create_field_detail_sync(media_instance, None)
                    charge_fields.append(fld)

                charges = ChargeDetail(
                    subtotal_id=charge_fields[0].id,
                    total_id=charge_fields[1].id,
                    currency_id=charge_fields[2].id,
                    baseCurrency_id=charge_fields[3].id,
                    conversionrate_id=charge_fields[4].id
                )
                self.session.add(charges)
                await self.session.flush()
            except Exception:
                import traceback
                traceback.print_exc()

            # STEP 6: Tax
            tax_raw = invoice_data.get("taxDetails") or {}
            tax_fields = []
        # await self.create_field_integer_detail_sync(media_instance,tax_raw.get(field))
        # if field in integer_fields else await self.create_field_detail_sync(media_instance,tax_raw.get(field))
            for field in [
                "taxableValue","totalTaxAmount","totalSgstAmount","totalCgstAmount","totalIgstAmount","totalVatAmount","taxAmountInWords","roundoff",'additionalChargesPercentage','additionalCharges',"serviceChargeRate",
                "serviceCharges","exciseRate","exciseCharges","shipping"
            ]:
                raw_data = tax_raw.get(field) if isinstance(tax_raw, dict) else None
                print(type(raw_data), 'tax_raw')
                field = self.converted_keyword.get(field, field)
                if field in self.integer_fields:
                    tax_fields.append(await self.create_field_integer_detail_sync(media_instance, raw_data))
                    if raw_data and raw_data.get('confidenceScore', 0) != 0:
                        print('i am in Tax detail')
                        currency_value = None
                        if isinstance(raw_data.get('currency'), dict):
                            currency_value = raw_data.get('currency', {}).get('value')
                        else:
                            currency_value = raw_data.get('currency')
                        if currency_value:
                            currency = CurrencyDetail(details_id=tax_fields[-1].id, currency=currency_value)
                            self.session.add(currency)
                            await self.session.flush()
                else:
                    tax_fields.append(await self.create_field_detail_sync(media_instance, raw_data))



            self.session.add_all(tax_fields)
            await self.session.flush()

            tax = TaxDetail(
                taxableValue_id=tax_fields[0].id,
                
                totalTaxAmount_id=tax_fields[1].id,
                sgstAmount_id=tax_fields[2].id,
                cgstAmount_id=tax_fields[3].id,
                igstAmount_id=tax_fields[4].id,
                vatAmount_id=tax_fields[5].id,
                taxAmountInWords_id=tax_fields[6].id,
                roundoff_id=tax_fields[7].id,
                additionalChargesPercentage_id=tax_fields[8].id,
                additionalCharges_id=tax_fields[9].id,
                serviceChargesPercentage_id=tax_fields[10].id,
                serviceCharges_id=tax_fields[11].id,
                exciseRate_id=tax_fields[12].id,
                exciseCharges_id=tax_fields[13].id,
                shipping_id=tax_fields[14].id


                
            )
            self.session.add(tax)
            await self.session.flush()

            # STEP 7: Bank
            bank_raw = invoice_data["companyBankDetails"]
            bank_fields = [await self.create_field_detail_sync(media_instance,bank_raw[field]) for field in [
                "accountHolderName", "bankName", "accountNo", "branchIfsc", "swiftCode"
            ]]
            
            self.session.add_all(bank_fields)
            await self.session.flush()

            bank = CompanyBankDetail(
                accountHolderName_id=bank_fields[0].id,
                bankName_id=bank_fields[1].id,
                accountNo_id=bank_fields[2].id,
                branchIfsc_id=bank_fields[3].id,
                swiftCode_id=bank_fields[4].id
            )
            self.session.add(bank)
            await self.session.flush()

            # STEP 8: Invoice
            invoice = Invoice(
                invoiceMedia_id=media_instance.id,
                invoiceNo_id=invoiceNo.id,
                ewayBillNo_id=ewayBillNo.id,
                date_id=date.id,
                ackNo_id=ackNo.id,
                ackDate_id=ackDate.id,
                modeOfPayment_id=modeOfPayment.id,
                supplierDetails_id=supplier.id,
                buyerDetails_id=buyer.id,
                consigneeDetails_id=consignee.id,
                charges_id=charges.id,
                taxDetails_id=tax.id,
                companyBankDetails_id=bank.id
            )
            self.session.add(invoice)
            await self.session.flush()

            # STEP 9: Items
            item_raw_list = invoice_data["items"]
            if isinstance(item_raw_list, dict):
                item_raw_list = [item_raw_list]

            for item_raw in item_raw_list:
                item_fields = []
                    # await self.create_field_integer_detail_sync(media_instance,item_raw.get(field))
                    # if field in integer_fields else await self.create_field_detail_sync(media_instance,item_raw.get(field))
                for field in [
                    "description", "hsnCode", "quantity", "unit", "rate", "discount", "amount","sgstRate","cgstRate","igstRate",
                    "vatRate","sgstAmount","cgstAmount","igstAmount","vatAmount","discountRate"

                ]:
                
                    raw_data=item_raw.get(field)
                    
                    if field in self.integer_fields:
                        print(field)
                        item_fields.append(await self.create_field_integer_detail_sync(media_instance, raw_data))
                        if raw_data['confidenceScore']!=0:
                            if isinstance(raw_data['currency'],dict):
                                currency_type=raw_data['currency']['value']
                            else:
                                currency_type=raw_data['currency']
                                print('i am in items from stored Json')
                                currency=CurrencyDetail(details_id=item_fields[-1].id,currency=currency_type)
                                self.session.add(currency)
                                await self.session.flush()
                    else:
                        item_fields.append(await self.create_field_detail_sync(media_instance, raw_data))

                
                self.session.add_all(item_fields)
                
                await self.session.flush()

                item = ItemDetail(
                    invoice_id=invoice.id,
                    description_id=item_fields[0].id,
                    hsnCode_id=item_fields[1].id,
                    quantity_id=item_fields[2].id,
                    unit_id=item_fields[3].id,
                    rate_id=item_fields[4].id,
                    discount_id=item_fields[5].id,
                    amount_id=item_fields[6].id,
                    sgstRate_id=item_fields[7].id,
                    cgstRate_id=item_fields[8].id,
                    igstRate_id=item_fields[9].id,
                    vatRate_id=item_fields[10].id,
                    sgstAmount_id=item_fields[11].id,
                    cgstAmount_id=item_fields[12].id,
                    igstAmount_id=item_fields[13].id,
                    vatAmount_id=item_fields[14].id,
                    discountPerecentage_id=item_fields[15].id
                )
                self.session.add(item)
                await self.session.flush()

            # Final commit
            await self.session.commit()
            await self.session.refresh(invoice)
            return invoice
        
        except Exception as e:

            print("Exception in Stored Json Func: ")
            print(e)

            return None
    
    async def get_field_detail(self, field_id: int,field_name: str = None):
        if field_id is None:
            return {"value": None, "confidenceScore": 0.0, "approved": False}
       
        field_name=self.converted_keyword.get(field_name,field_name)
        if field_name in self.integer_fields:
            result = await self.session.get(FieldIntegerDetail, field_id)
        else:
            result = await self.session.get(FieldDetail, field_id)

        if result:
            if field_name in self.integer_fields:
                 currency=await self.session.execute(select(CurrencyDetail).where(CurrencyDetail.details_id==result.id))
                 currency_detail=currency.scalar_one_or_none()
                 print(f'in edit and this is the currency detail {field_name}')
                 print(result.id)
                 return {
                "value": result.value,
                "confidenceScore": result.confidenceScore,
                "currency":{
                    "value":currency_detail.currency if currency_detail else None,
                    "approved":currency_detail.approved if currency_detail else None

                },
                "approved": result.approved,
            }
            

            return {
                "value": result.value,
                "confidenceScore": result.confidenceScore,
                "approved": result.approved,
            }
        return {"value": None, "confidenceScore": 0.0, "approved": False}

    async def get_invoice_details(self, media_id: int,
        username:str,
        company: str,
        sTatus: Optional[int] = 2,
        search: Optional[str] = None,
        sortKey: Optional[str] = "createdAt",
        sortDirection: Optional[int] = 1,
        invoice_sequence:Optional[int]=0,
        ):
        prev_next_invoices=await self.get_prev_next_id(media_id,company,username,sortKey,sortDirection,search,sTatus)
        # company: str,
        # sTatus: Optional[int] = 2,
        # search: Optional[str] = None,
        # sortKey: Optional[str] = "createdAt",
        # # sortDirection: Optional[int] = 1):
        

        invoice_crud = InvoiceCRUD(self.session)

        media = await self.session.get(InvoiceMedia, media_id)
        if not media:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_MEDIA_NOT_FOUND}
                )
        result = await self.session.execute(
            select(Invoice).where(Invoice.invoiceMedia_id == media_id)
        )
        invoices = result.scalars().all()
        invoice = invoices[invoice_sequence]

        if not invoice:
            # raise HTTPException(status_code=404, detail=message.INVOICE_NOT_FOUND)
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_NOT_FOUND}
                )
        from app.constants import REGEX_PATTERNS, REQUIRED_FIELDS, VALUE_TYPE, REGEX_IGNORE_FIELDS

        def get_regex_and_message(field_name: str):
            regex = REGEX_PATTERNS.patterns.get(field_name)
            message = REGEX_PATTERNS.message.get(field_name)
            return regex, message

        def is_required(section: str, field: str):
            return field in REQUIRED_FIELDS.fields.get(section, [])

        def get_value_type(field: str):
            # Customize as needed
            return VALUE_TYPE.NUMBER if field in {"amount", "rate", "quantity", "total", "subtotal", "shipping", "taxableValue","cgstAmount","sgstAmount","igstAmount","vatAmount","totalTaxAmount"} else VALUE_TYPE.STR

        async def get_fields_map(field_ids: dict, section_name: str):
            result = {}
            for field_name, field_id in field_ids.items():
                field_data = await invoice_crud.get_field_detail(field_id, field_name)
                if not field_data:
                    continue

                regex, regex_message = get_regex_and_message(field_name)

                # Skip regex validation for ignored sections
                if section_name.lower() == REGEX_IGNORE_FIELDS.CONSIGNEE.lower():
                    regex = None
                    regex_message = None

                result[field_name] = {
                    **field_data,
                    "regex": regex,
                    "regexMessage": regex_message,
                    "required": is_required(section_name, field_name),
                    "valueType": get_value_type(field_name)
                }
            return result




        supplier = await self.session.get(SupplierDetail, invoice.supplierDetails_id)
        invoice_data = {
            "supplierDetails":await get_fields_map({
            "name": supplier.name_id,
            
            "contact": supplier.contact_id,
            "gstin": supplier.gstin_id,
            "vatNo":supplier.vatNo_id,
            "stateName": supplier.stateName_id,
            "code": supplier.code_id,
            "email": supplier.email_id,
            "companyPan": supplier.companyPan_id,
            "address": supplier.address_id,
        },"supplierDetails")
        }

        buyer = await self.session.get(BuyerDetail, invoice.buyerDetails_id)
        invoice_data["buyerDetails"] = await get_fields_map({
            "name": buyer.name_id,
            
            "gstin": buyer.gstin_id,
            "vatNo":buyer.vatNo_id,
            "stateName": buyer.stateName_id,
            "code": buyer.code_id,
            "address": buyer.address_id,
        },"buyerDetails")



        tax = await self.session.get(TaxDetail, invoice.taxDetails_id)
        invoice_data["taxDetails"] = await get_fields_map({
            "taxableValue": tax.taxableValue_id,
            "totalTaxAmount": tax.totalTaxAmount_id,
            
            "totalCgstAmount": tax.cgstAmount_id,
           
            "totalSgstAmount": tax.sgstAmount_id,
            
            "totalIgstAmount": tax.igstAmount_id,
            
            "totalVatAmount":tax.vatAmount_id,
            "serviceChargeRate":tax.serviceChargesPercentage_id,
            "serviceCharges":tax.serviceCharges_id,
            "exciseRate":tax.exciseRate_id,
            "exciseCharges":tax.exciseCharges_id,

            "taxAmountInWords": tax.taxAmountInWords_id,
        },"taxDetails")
        invoice_data["taxDetails"]["taxAmountInWords"]["currency"] = invoice_data["taxDetails"]["totalTaxAmount"]["currency"]


            
            

        round_off_details= await get_fields_map({ "roundoff":tax.roundoff_id},"taxDetails")
        round_off_detail=dict()
        round_off_detail['roundOff']=round_off_details['roundoff']
        invoice_data['roundOff']=round_off_detail

        
        # charges_map = await get_fields_map({"additionalCharges": tax.additionalCharges_id}, "taxDetails")
        # percentage_map = await get_fields_map({"additionalChargesPercentage": tax.additionalChargesPercentage_id}, "taxDetails")

       
        # invoice_data["additionalCharges"] = {**charges_map, **percentage_map}


        items_result = await self.session.execute(
            select(ItemDetail).where(ItemDetail.invoice_id == invoice.id)
        )
        items = items_result.scalars().all()

        invoice_data["items"] = []
        for item in items:
            field_ids = {
                "description": item.description_id,
                "hsnCode": item.hsnCode_id,
                "quantity": item.quantity_id,
                "unit": item.unit_id,
                "rate": item.rate_id,
                "discount": item.discount_id,
                "amount": item.amount_id,
                "sgstRate":item.sgstRate_id,
                "sgstAmount":item.sgstAmount_id,
                "cgstRate":item.cgstRate_id,
                "cgstAmount":item.cgstAmount_id,
                "igstRate":item.igstRate_id,
                "igstAmount":item.igstAmount_id,
                "vatRate":item.vatRate_id,
                "vatAmount":item.vatAmount_id,
                "discountPercentage":item.discountPerecentage_id,
                

                
            }

            item_fields = await get_fields_map(field_ids, "items")

            invoice_data["items"].append({
                "id": item.id,
                "invoice": item.invoice_id,
                **item_fields  
            })
        invoice_data["invoiceDetails"] =   await get_fields_map({
          
                "invoiceNo": invoice.invoiceNo_id,
                "ewayBillNo": invoice.ewayBillNo_id,
                "date": invoice.date_id,
                "ackNo": invoice.ackNo_id,
                "ackDate": invoice.ackDate_id,
                "modeOfPayment": invoice.modeOfPayment_id,
            },"invoiceDetails")
        consignee = await self.session.get(ConsigneeDetail, invoice.consigneeDetails_id)
        invoice_data["consigneeDetails"] = await get_fields_map({
            "name": consignee.name_id,
            "address": consignee.address_id,
            "gstin": consignee.gstin_id,
            "vatNo":consignee.vatNo_id,
            "stateName": consignee.stateName_id,
            "code": consignee.code_id,
        },"consigneeDetails")

        charges = await self.session.get(ChargeDetail, invoice.charges_id)
        invoice_data["conversion"] = await get_fields_map({
            # "subtotal": charges.subtotal_id,
            # "discount": charges.discount_id,
            # "shipping": charges.shipping_id,
            # "total": charges.total_id,
            "currency":charges.currency_id,
            'BaseCurrency':charges.baseCurrency_id,
            'conversionRate':charges.conversionrate_id
        },"charges")
        bank = await self.session.get(CompanyBankDetail, invoice.companyBankDetails_id)
        invoice_data["companyBankDetails"] = await get_fields_map({
            "accountHolderName": bank.accountHolderName_id,
            "bankName": bank.bankName_id,
            "accountNo": bank.accountNo_id,
            "branchIfsc": bank.branchIfsc_id,
            "swiftCode": bank.swiftCode_id,
        },"companyBankDetails")
        
        if media.type==FILE_TYPES.IMAGE:
            mediaurl=media.mediaUrl
        else:
            mediaurl=media.fileUrl
        return {
            "data": {
                "id": media.id,
                "mediaUrl": f"{settings.MEDIA_URL}{mediaurl}",
                
                "createdAt": media.createdAt,
                "type": media.type,
                "approved": media.approved,
                "data": invoice_data,
            },
            "prevId":prev_next_invoices[0],
            "nextId":prev_next_invoices[1],
            "message": "Data fetched successfully"
        }
    async def get_invoice_details1(self, media_id: int):
        

        invoice_crud = InvoiceCRUD(self.session)

        media = await self.session.get(InvoiceMedia, media_id)
        if not media:
            # raise HTTPException(status_code=404, detail=message.INVOICE_MEDIA_NOT_FOUND)
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_NOT_FOUND}
                )
        result = await self.session.execute(
            select(Invoice).where(Invoice.invoiceMedia_id == media_id)
        )
        # Use first() to tolerate multiple Invoice rows for the same media and return the first one
        invoice = result.scalars().first()

        if not invoice:
            # raise HTTPException(status_code=404, detail=message.INVOICE_NOT_FOUND)
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_NOT_FOUND}
                )

        from app.constants import REGEX_PATTERNS, REQUIRED_FIELDS, VALUE_TYPE, REGEX_IGNORE_FIELDS

        def get_regex_and_message(field_name: str):
            regex = REGEX_PATTERNS.patterns.get(field_name)
            message = REGEX_PATTERNS.message.get(field_name)
            return regex, message

        def is_required(section: str, field: str):
            return field in REQUIRED_FIELDS.fields.get(section, [])

        def get_value_type(field: str):
            # Customize as needed
            return VALUE_TYPE.NUMBER if field in {"amount", "rate", "quantity", "total", "subtotal", "shipping", "taxableValue","cgstAmount","sgstAmount","igstAmount","totalTaxAmount"} else VALUE_TYPE.STR

        async def get_fields_map(field_ids: dict, section_name: str):
            result = {}
            for field_name, field_id in field_ids.items():
                field_data = await invoice_crud.get_field_detail(field_id, field_name)
                if not field_data:
                    continue

                regex, regex_message = get_regex_and_message(field_name)

                # Skip regex validation for ignored sections
                if section_name.lower() == REGEX_IGNORE_FIELDS.CONSIGNEE.lower():
                    regex = None
                    regex_message = None

                result[field_name] = {
                    **field_data,
                    "regex": regex,
                    "regexMessage": regex_message,
                    "required": is_required(section_name, field_name),
                    "valueType": get_value_type(field_name)
                }
            return result


        invoice_data = {
            "invoiceDetails": await get_fields_map({
                "invoiceNo": invoice.invoiceNo_id,
                "ewayBillNo": invoice.ewayBillNo_id,
                "date": invoice.date_id,
                "ackNo": invoice.ackNo_id,
                "ackDate": invoice.ackDate_id,
                "modeOfPayment": invoice.modeOfPayment_id,
            },"invoiceDetails")
        }

        supplier = await self.session.get(SupplierDetail, invoice.supplierDetails_id)
        invoice_data["supplierDetails"] = await get_fields_map({
            "name": supplier.name_id,
            "address": supplier.address_id,
            "contact": supplier.contact_id,
            "gstin": supplier.gstin_id,
            "stateName": supplier.stateName_id,
            "code": supplier.code_id,
            "email": supplier.email_id,
            "companyPan": supplier.companyPan_id,
        },"supplierDetails")

        buyer = await self.session.get(BuyerDetail, invoice.buyerDetails_id)
        invoice_data["buyerDetails"] = await get_fields_map({
            "name": buyer.name_id,
            "address": buyer.address_id,
            "gstin": buyer.gstin_id,
            "stateName": buyer.stateName_id,
            "code": buyer.code_id,
        },"buyerDetails")

        consignee = await self.session.get(ConsigneeDetail, invoice.consigneeDetails_id)
        invoice_data["consigneeDetails"] = await get_fields_map({
            "name": consignee.name_id,
            "address": consignee.address_id,
            "gstin": consignee.gstin_id,
            "stateName": consignee.stateName_id,
            "code": consignee.code_id,
        },"consigneeDetails")

        charges = await self.session.get(ChargeDetail, invoice.charges_id)
        # ChargeDetail does not contain `shipping_id` (it's on TaxDetail).
        # Build the charges map only from fields present on ChargeDetail.
        invoice_data["charges"] = await get_fields_map({
            "subtotal": charges.subtotal_id,
            "discount": charges.discount_id,
            "total": charges.total_id,
        },"charges")

        tax = await self.session.get(TaxDetail, invoice.taxDetails_id)
        # Include `shipping` from TaxDetail (where it is defined)
        invoice_data["taxDetails"] = await get_fields_map({
            "taxableValue": tax.taxableValue_id,
            "cgstRate": tax.cgstRate_id,
            "cgstAmount": tax.cgstAmount_id,
            "sgstRate": tax.sgstRate_id,
            "sgstAmount": tax.sgstAmount_id,
            "igstRate": tax.igstRate_id,
            "igstAmount": tax.igstAmount_id,
            "totalTaxAmount": tax.totalTaxAmount_id,
            "shipping": tax.shipping_id,
            "taxAmountInWords": tax.taxAmountInWords_id,
        },"taxDetails")

        bank = await self.session.get(CompanyBankDetail, invoice.companyBankDetails_id)
        invoice_data["companyBankDetails"] = await get_fields_map({
            "accountHolderName": bank.accountHolderName_id,
            "bankName": bank.bankName_id,
            "accountNo": bank.accountNo_id,
            "branchIfsc": bank.branchIfsc_id,
            "swiftCode": bank.swiftCode_id,
        },"companyBankDetails")

        items_result = await self.session.execute(
            select(ItemDetail).where(ItemDetail.invoice_id == invoice.id)
        )
        items = items_result.scalars().all()

        invoice_data["items"] = []
        for item in items:
            field_ids = {
                "description": item.description_id,
                "hsnCode": item.hsnCode_id,
                "quantity": item.quantity_id,
                "unit": item.unit_id,
                "rate": item.rate_id,
                "discount": item.discount_id,
                "amount": item.amount_id,
            }

            item_fields = await get_fields_map(field_ids, "items")

            invoice_data["items"].append({
                "id": item.id,
                "invoice": item.invoice_id,
                **item_fields  # Unpack the field data, including regex, required, etc.
            })

        return {
            
                "id": media.id,
                "mediaUrl": f"{settings.MEDIA_URL}{media.mediaUrl}",
                "fileUrl": f"{settings.MEDIA_URL}{media.fileUrl}",
                "createdAt": media.createdAt,
                "type": media.type,
                "approved": media.approved,
                "data": invoice_data,
            
            
        }

    async def delete_items(self,invoice_id:int):
        await self.session.execute(delete(ItemDetail).where(ItemDetail.invoice_id == invoice_id))
    
    

    # async def get_field_json_detail(self,field_id: int):
    #     if field_id is None:
    #         return {"value": None}

    #     result = await self.session.get(FieldDetail, field_id)
    #     if result:
    #         return {
    #             "value": result.value
    #         }
    #     return {"value": None}
   
    async def get_field_json_detail(self,field_id: int,field_name:str=None):
        if field_id is None:
            return None

        if field_name in self.integer_fields:
            result = await self.session.get(FieldIntegerDetail, field_id)
        else:
            result = await self.session.get(FieldDetail, field_id)

        # result=str(result.value)

        # if result is not "None":
        #     return  None

        # print("Type of VALUE", type(result.value))
        
        if isinstance(result.value, decimal.Decimal):
            result.value = float(result.value)

        # print("After Type", type(result.value))
        # print("after value",result.value)

        return  result.value




    async def get_invoice_json_details(self,media_id: int):
        invoice_crud = InvoiceCRUD(self.session)

        media = await self.session.get(InvoiceMedia, media_id)
        if not media:
            # raise HTTPException(status_code=404, detail=message.INVOICE_MEDIA_NOT_FOUND)
            
            return None

        result = await self.session.execute(
            select(Invoice).where(Invoice.invoiceMedia_id == media_id)
        )
        #invoice = result.scalar_one_or_none()
        invoice = result.scalars().first()

        if not invoice:
            # raise HTTPException(status_code=404, detail=message.INVOICE_NOT_FOUND)

            return None
        # Helper for batch field detail retrieval
        async def get_fields_map(field_ids: dict):
            return {
                key: await invoice_crud.get_field_json_detail(value,key)
                for key, value in field_ids.items()
            }

        invoice_data = {
            "invoiceDetails": await get_fields_map({
                "invoiceNo": invoice.invoiceNo_id,
                "ewayBillNo": invoice.ewayBillNo_id,
                "date": invoice.date_id,
                "ackNo": invoice.ackNo_id,
                "ackDate": invoice.ackDate_id,
                "modeOfPayment": invoice.modeOfPayment_id,
            })
        }

        supplier = await self.session.get(SupplierDetail, invoice.supplierDetails_id)
        invoice_data["supplierDetails"] = await get_fields_map({
            "name": supplier.name_id,
            "address": supplier.address_id,
            "contact": supplier.contact_id,
            "gstin": supplier.gstin_id,
            "stateName": supplier.stateName_id,
            "code": supplier.code_id,
            "email": supplier.email_id,
            "companyPan": supplier.companyPan_id,
        })

        buyer = await self.session.get(BuyerDetail, invoice.buyerDetails_id)
        invoice_data["buyerDetails"] = await get_fields_map({
            "name": buyer.name_id,
            "address": buyer.address_id,
            "gstin": buyer.gstin_id,
            "stateName": buyer.stateName_id,
            "code": buyer.code_id,
        })

        consignee = await self.session.get(ConsigneeDetail, invoice.consigneeDetails_id)
        invoice_data["consigneeDetails"] = await get_fields_map({
            "name": consignee.name_id,
            "address": consignee.address_id,
            "gstin": consignee.gstin_id,
            "stateName": consignee.stateName_id,
            "code": consignee.code_id,
        })

        charges = await self.session.get(ChargeDetail, invoice.charges_id)
        # ChargeDetail doesn't define `shipping_id` — shipping is stored on TaxDetail.
        invoice_data["charges"] = await get_fields_map({
            "subtotal": charges.subtotal_id,
            "discount": charges.discount_id,
            "total": charges.total_id,
        })

        tax = await self.session.get(TaxDetail, invoice.taxDetails_id)
        # Include shipping from TaxDetail (where it's defined)
        invoice_data["taxDetails"] = await get_fields_map({
            "taxableValue": tax.taxableValue_id,
            "cgstRate": tax.cgstRate_id,
            "cgstAmount": tax.cgstAmount_id,
            "sgstRate": tax.sgstRate_id,
            "sgstAmount": tax.sgstAmount_id,
            "igstRate": tax.igstRate_id,
            "igstAmount": tax.igstAmount_id,
            "shipping": tax.shipping_id,
            "totalTaxAmount": tax.totalTaxAmount_id,
            "taxAmountInWords": tax.taxAmountInWords_id,
        })

        bank = await self.session.get(CompanyBankDetail, invoice.companyBankDetails_id)
        invoice_data["companyBankDetails"] = await get_fields_map({
            "accountHolderName": bank.accountHolderName_id,
            "bankName": bank.bankName_id,
            "accountNo": bank.accountNo_id,
            "branchIfsc": bank.branchIfsc_id,
            "swiftCode": bank.swiftCode_id,
        })

        # Items
        items_result = await self.session.execute(
            select(ItemDetail).where(ItemDetail.invoice_id == invoice.id)
        )
        items = items_result.scalars().all()

        invoice_data["items"] = []
        for item in items:
            invoice_data["items"].append({
                "id": item.id,
                "description": await invoice_crud.get_field_json_detail(item.description_id,"description"),
                "hsnCode": await invoice_crud.get_field_json_detail(item.hsnCode_id,"hsnCode"),
                "quantity": await invoice_crud.get_field_json_detail(item.quantity_id,"quantity"),
                "unit": await invoice_crud.get_field_json_detail(item.unit_id,"unit"),
                "rate": await invoice_crud.get_field_json_detail(item.rate_id,"rate"),
                "discount": await invoice_crud.get_field_json_detail(item.discount_id,"discount"),
                "amount": await invoice_crud.get_field_json_detail(item.amount_id,"amount"),
            })

        return invoice_data
            
            


#     async def get_invoices_list(
#         self,
#         company:str,
#         username:str,
#         page: int = 1,
#         limit: int = 10,
#         sortKey: Optional[str] = "createdAt",
#         sortDirection: int = 1,
#         search: Optional[str] = None,
#         status: Optional[int] = 2,
#     ):
#         offset = (page - 1) * limit
#         print("Sort crud:", sortKey)
#         user_crud=UserCRUD(self.session)
#         user=await user_crud.get_by_email(username)
#         company_crud=UserCRUD(self.session)
#         company_obj=await company_crud.get_by_name(company,user.id)
        
#         # print(sortKey)
#         # Create aliases for all tables that might be joined multiple times
#         InvoiceMediaAlias = aliased(InvoiceMedia, name="invoice_media_alias")
#         SupplierDetailAlias = aliased(SupplierDetail, name="supplier_detail_alias")
#         NameFieldAlias = aliased(FieldDetail, name="name_field_alias")
#         InvoiceNoFieldAlias = aliased(FieldDetail, name="invoice_no_field_alias")
#         InvoiceNoFieldAlias2= aliased(FieldDetail, name="invoice_no_field_alias2")
       
#         IntegerFieldAlias=aliased(FieldIntegerDetail,name="integer_name_field")
#         invoiceAlias=aliased(Invoice,name="invoice_name")
        
#         # Base query with relationships
#         query = select(Invoice).options(
#             joinedload(Invoice.supplier_details),
#             joinedload(Invoice.charge_details),
#             joinedload(Invoice.invoice_media),
#             # Remove date_id and invoiceNo_id from joinedload
#         ).where(
#             Invoice.invoice_media.has(is_stored=1, user=user.id,user_company=company_obj.id)
#         )


        
#         # Keep track of which tables we've already joined
#         joined_invoice_media = False
#         joined_supplier_details = False
#         joined_name_field = False
#         joined_invoice_no_field = False
        
#         # Status filter
#         if status !=2:
#             query = query.join(InvoiceMediaAlias, InvoiceMediaAlias.id == Invoice.invoiceMedia_id)
#             query = query.filter(InvoiceMediaAlias.approved == status)
#             joined_invoice_media = True
        
#         # Search filter
       
      

#         if search:
#             search_pattern = f"%{search.lower()}%"

#             # Join supplier -> name
#             if not joined_supplier_details:
#                 query = query.join(SupplierDetailAlias, SupplierDetailAlias.id == Invoice.supplierDetails_id)
#                 joined_supplier_details = True

#             query = query.join(NameFieldAlias, NameFieldAlias.id == SupplierDetailAlias.name_id)
#             joined_name_field = True

#             # Join invoiceNo
#             query = query.join(InvoiceNoFieldAlias, InvoiceNoFieldAlias.id == Invoice.invoiceNo_id)
#             joined_invoice_no_field = True

#             # Apply filter
#             query = query.filter(
#                 or_(
#                     func.lower(NameFieldAlias.value).like(search_pattern),
#                     func.lower(InvoiceNoFieldAlias.value).like(search_pattern)
#                 )
#             )


#         # Sorting logic
#         sort_column = Invoice.id  # default
#         if sortKey == "vendor":
#             if not joined_supplier_details:
#                 query = query.join(SupplierDetailAlias, SupplierDetailAlias.id == Invoice.supplierDetails_id)
#                 joined_supplier_details = True
            
#             if not joined_name_field:
#                 query = query.join(NameFieldAlias, NameFieldAlias.id == SupplierDetailAlias.name_id)
#                 joined_name_field = True
            
#             sort_column = NameFieldAlias.value
        
#         elif sortKey == "invoiceNo":
#             query = query.join(InvoiceNoFieldAlias2, InvoiceNoFieldAlias2.id == Invoice.invoiceNo_id)
           
#             joined_invoice_no_field = True
#             sort_column = InvoiceNoFieldAlias2.value
           
        
#         elif sortKey == "createdAt":
#             if not joined_invoice_media:
#                 query = query.join(InvoiceMediaAlias, InvoiceMediaAlias.id == Invoice.invoiceMedia_id)
#                 joined_invoice_media = True
            
#             sort_column = InvoiceMediaAlias.createdAt
#         elif sortKey=="amount":
#             query=query.join(ChargeDetail,ChargeDetail.id==Invoice.charges_id)
#             query = query.join(IntegerFieldAlias, IntegerFieldAlias.id == ChargeDetail.total_id)
#             sort_column=IntegerFieldAlias.value
#         else:
#             if not joined_invoice_media:
#                 query = query.join(InvoiceMediaAlias, InvoiceMediaAlias.id == Invoice.invoiceMedia_id)
#                 joined_invoice_media = True
            
#             sort_column = InvoiceMediaAlias.createdAt

        
        
#         query = query.order_by(asc(sort_column) if sortDirection == 1 else desc(sort_column))
#         # print(
#         #     query.compile(
#         #         dialect=mysql.dialect(),
#         #         compile_kwargs={"literal_binds": True}
#         #     )
#         # )
        
#         # Total count
      
#         # print(results)
        
#         # Format results
#         data = []
        
#         result = await self.session.execute(
# select(InvoiceMedia).where(InvoiceMedia.is_stored == 2,InvoiceMedia.user == user.id,
#         InvoiceMedia.user_company == company_obj.id)
# )
#         invoice_media_list = result.scalars().all()
    

#         for invoice in invoice_media_list:
#             data.append({
#                 "id": invoice.id,
#                 "invoiceNo": "",
#                 "vendor": "",
#                 "amount": "",
#                 "date": "",
#                 "createdAt": invoice.createdAt,
#                 "status": 2 
#             })
#         else:
#             filtered_query = query 
#             total_query = filtered_query.with_only_columns(func.count()).order_by(None)
#             total = await self.session.scalar(total_query)
            
#             # Pagination
#             query = query.offset(offset).limit(limit)
#             results = (await self.session.execute(query)).scalars().all()
#             for invoice in results:
#                 print("in for loop of results")
                
#                 invoice_no = await self.session.get(FieldDetail, invoice.invoiceNo_id)
#                 vendor_name = await self.session.get(FieldDetail, invoice.supplier_details.name_id)
#                 amount = await self.session.get(FieldIntegerDetail, invoice.charge_details.total_id)
#                 date = await self.session.get(FieldDetail, invoice.date_id)
            
#                 result=await self.session.execute(select(InvoiceMedia).where(InvoiceMedia.is_stored==1))
                

#                 data.append({
#                     "id": invoice.invoiceMedia_id,
#                     "invoiceNo": invoice_no.value if invoice_no else None,
#                     "vendor": vendor_name.value if vendor_name else None,
#                     "amount": amount.value if amount else None,
#                     "date": date.value if date else None,
#                     "createdAt": invoice.invoice_media.createdAt if invoice.invoice_media else None,
#                     "status": 1 if invoice.invoice_media.approved else 0
#                 })


#         return {
#             "data": data,
#             "total": total,
#             "page": page,
#             "limit": limit,
#             "message": "Data fetched successfully",
#         }
    async def get_invoices_list(
    self,
    company: str,
    username: str,
    page: int = 1,
    limit: int = 10,
    sortKey: Optional[str] = "createdAt",
    sortDirection: int = 1,
    search: Optional[str] = None,
    status: Optional[int] = 2,
):
        offset = (page - 1) * limit
        user_crud = UserCRUD(self.session)
        user = await user_crud.get_by_email(username)
        company_crud = UserCRUD(self.session)
        company_obj = await company_crud.get_by_name(company, user.id)

        InvoiceMediaAlias = aliased(InvoiceMedia, name="invoice_media_alias")
        SupplierDetailAlias = aliased(SupplierDetail, name="supplier_detail_alias")
        NameFieldAlias = aliased(FieldDetail, name="name_field_alias")
        InvoiceNoFieldAlias = aliased(FieldDetail, name="invoice_no_field_alias")
        InvoiceNoFieldAlias2 = aliased(FieldDetail, name="invoice_no_field_alias2")
        IntegerFieldAlias = aliased(FieldIntegerDetail, name="integer_name_field")
        search_available=False

        data = []

        
        if status == 3:
            result = await self.session.execute(
                select(InvoiceMedia).where(
                    InvoiceMedia.is_stored == 2,
                    InvoiceMedia.user == user.id,
                    InvoiceMedia.user_company == company_obj.id
                )
            )
            invoice_media_list = result.scalars().all()
            total = len(invoice_media_list)

            for invoice in invoice_media_list[offset:offset + limit]: 
                data.append({
                    "id": invoice.id,
                    "invoiceNo": "",
                    "vendor": "",
                    "amount": "",
                    "date": "",
                    "createdAt": invoice.createdAt,
                    "status": 3,
                    "percentage":invoice.status
                })

            return {
                "data": data,
                "total": total,
                "page": page,
                "limit": limit,
                "message": "Data fetched successfully",
            }

    
        query = select(Invoice).options(
            joinedload(Invoice.supplier_details),
            joinedload(Invoice.charge_details),
            joinedload(Invoice.invoice_media),
        ).where(
            Invoice.invoice_media.has(
                is_stored=1,
                user=user.id,
                user_company=company_obj.id
            )
        )


        joined_invoice_media = joined_supplier_details = joined_name_field = joined_invoice_no_field = False

        if status != 2:
            query = query.join(InvoiceMediaAlias, InvoiceMediaAlias.id == Invoice.invoiceMedia_id)
            query = query.filter(InvoiceMediaAlias.approved == status)
            joined_invoice_media = True

        if search:
            search_pattern = f"%{search.lower()}%"
            search_available=True

            if not joined_supplier_details:
                query = query.join(SupplierDetailAlias, SupplierDetailAlias.id == Invoice.supplierDetails_id)
                joined_supplier_details = True

            query = query.join(NameFieldAlias, NameFieldAlias.id == SupplierDetailAlias.name_id)
            query = query.join(InvoiceNoFieldAlias, InvoiceNoFieldAlias.id == Invoice.invoiceNo_id)
            joined_name_field = True
            joined_invoice_no_field = True

            query = query.filter(
                or_(
                    func.lower(NameFieldAlias.value).like(search_pattern),
                    func.lower(InvoiceNoFieldAlias.value).like(search_pattern)
                )
            )

        sort_column = Invoice.id
        if sortKey == "vendor":
            if not joined_supplier_details:
                query = query.join(SupplierDetailAlias, SupplierDetailAlias.id == Invoice.supplierDetails_id)
            if not joined_name_field:
                query = query.join(NameFieldAlias, NameFieldAlias.id == SupplierDetailAlias.name_id)
            sort_column = NameFieldAlias.value

        elif sortKey == "invoiceNo":
            query = query.join(InvoiceNoFieldAlias2, InvoiceNoFieldAlias2.id == Invoice.invoiceNo_id)
            sort_column = InvoiceNoFieldAlias2.value

        elif sortKey == "createdAt":
            if not joined_invoice_media:
                query = query.join(InvoiceMediaAlias, InvoiceMediaAlias.id == Invoice.invoiceMedia_id)
            sort_column = InvoiceMediaAlias.createdAt

        elif sortKey == "amount":
            query = query.join(ChargeDetail, ChargeDetail.id == Invoice.charges_id)
            query = query.join(IntegerFieldAlias, IntegerFieldAlias.id == ChargeDetail.total_id)
            sort_column = IntegerFieldAlias.value

        query = query.order_by(asc(sort_column) if sortDirection == 1 else desc(sort_column))
        if status==2 and not search_available:
        
            result = await self.session.execute(
                            select(InvoiceMedia).where(InvoiceMedia.is_stored == 2,InvoiceMedia.user == user.id,
                                    InvoiceMedia.user_company == company_obj.id)
                            )
            invoice_media_list = result.scalars().all()
        

            for invoice in invoice_media_list:
                data.append({
                    "id": invoice.id,
                    "invoiceNo": "",
                    "vendor": "",
                    "amount": "",
                    "date": "",
                    "createdAt": invoice.createdAt,
                    "status": 2 ,
                    "percentage":invoice.status
                })

        # total_query = query.with_only_columns(func.count()).order_by(None)
        # total = await self.session.scalar(total_query)

       
        # paginated_query = query.offset(offset).limit(limit)
        # results = (await self.session.execute(paginated_query)).scalars().all()
        results=(await self.session.execute(query)).scalars().all()

        for invoice in results:
            invoice_no = await self.session.get(FieldDetail, invoice.invoiceNo_id)
            vendor_name = await self.session.get(FieldDetail, invoice.supplier_details.name_id)
            amount = await self.session.get(FieldIntegerDetail, invoice.charge_details.total_id)
            date = await self.session.get(FieldDetail, invoice.date_id)
            currency=await self.session.get(FieldDetail,invoice.charge_details.currency_id)

            data.append({
                "id": invoice.invoiceMedia_id,
                "invoiceNo": invoice_no.value if invoice_no else None,
                "vendor": vendor_name.value if vendor_name else None,
                "amount": amount.value if amount else None,
                "date": date.value if date else None,
                "createdAt": invoice.invoice_media.createdAt if invoice.invoice_media else None,
                "status": 1 if invoice.invoice_media.approved else 0,
                "currency":currency.value if currency else None
            })
        paginated_data = data[offset:offset + limit]
        total = len(data)

        return {
            "data": paginated_data,
            "total": total,
            "page": page,
            "limit": limit,
            "message": "Data fetched successfully",
        }


    # async def get_invoices_list(
    #     self,
    #     page: int = 1,
    #     limit: int = 10,
    #     sortKey: Optional[str] = "createdAt",
    #     sortDirection: int = 1,
    #     search: Optional[str] = None,
    #     status: Optional[int] = 2,
    # ):
    #     offset = (page - 1) * limit
    #     STATUS_ALL = 2

    #     # Aliases
    #     InvoiceMediaAlias = aliased(InvoiceMedia, name="invoice_media_alias")
    #     SupplierDetailAlias = aliased(SupplierDetail, name="supplier_detail_alias")
    #     NameFieldAlias = aliased(FieldDetail, name="name_field_alias")
    #     InvoiceNoFieldAlias = aliased(FieldDetail, name="invoice_no_field_alias")
    #     IntegerFieldAlias = aliased(FieldIntegerDetail, name="integer_name_field")

    #     # Base query
    #     query = select(Invoice).options(
    #         selectinload(Invoice.invoiceNo_id),
    #         selectinload(Invoice.date_id),
    #         selectinload(Invoice.invoice_media),
    #         selectinload(Invoice.supplier_details).selectinload(SupplierDetail.name_id),
    #         selectinload(Invoice.charge_details).selectinload(ChargeDetail.total_id),
    #     ).where(
    #         Invoice.invoice_media.has(is_stroed=True)
    #     )

    #     # Track joins
    #     joined_supplier_details = False
    #     joined_name_field = False
    #     joined_invoice_no_field = False
    #     joined_invoice_media = False
    #     joined_charge_details = False

    #     # Filter by status
    #     if status != STATUS_ALL:
    #         query = query.join(InvoiceMediaAlias, InvoiceMediaAlias.id == Invoice.invoiceMedia_id)
    #         query = query.filter(InvoiceMediaAlias.approved == status)
    #         joined_invoice_media = True

    #     # Search filter
    #     if search:
    #         search_pattern = f"%{search.lower()}%"

    #         if not joined_supplier_details:
    #             query = query.join(SupplierDetailAlias, SupplierDetailAlias.id == Invoice.supplierDetails_id)
    #             joined_supplier_details = True

    #         if not joined_name_field:
    #             query = query.join(NameFieldAlias, NameFieldAlias.id == SupplierDetailAlias.name_id)
    #             joined_name_field = True

    #         if not joined_invoice_no_field:
    #             query = query.join(InvoiceNoFieldAlias, InvoiceNoFieldAlias.id == Invoice.invoiceNo_id)
    #             joined_invoice_no_field = True

    #         query = query.filter(
    #             or_(
    #                 func.lower(NameFieldAlias.value).like(search_pattern),
    #                 func.lower(InvoiceNoFieldAlias.value).like(search_pattern)
    #             )
    #         )

    #     # Sorting logic
    #     sort_column = Invoice.id  # default

    #     if sortKey == "vendor":
    #         if not joined_supplier_details:
    #             query = query.join(SupplierDetailAlias, SupplierDetailAlias.id == Invoice.supplierDetails_id)
    #             joined_supplier_details = True
    #         if not joined_name_field:
    #             query = query.join(NameFieldAlias, NameFieldAlias.id == SupplierDetailAlias.name_id)
    #             joined_name_field = True
    #         sort_column = NameFieldAlias.value

    #     elif sortKey == "invoiceNo":
    #         if not joined_invoice_no_field:
    #             query = query.join(InvoiceNoFieldAlias, InvoiceNoFieldAlias.id == Invoice.invoiceNo_id)
    #             joined_invoice_no_field = True
    #         sort_column = InvoiceNoFieldAlias.value

    #     elif sortKey == "createdAt":
    #         if not joined_invoice_media:
    #             query = query.join(InvoiceMediaAlias, InvoiceMediaAlias.id == Invoice.invoiceMedia_id)
    #             joined_invoice_media = True
    #         sort_column = InvoiceMediaAlias.createdAt

    #     elif sortKey == "amount":
    #         if not joined_charge_details:
    #             query = query.join(ChargeDetail, ChargeDetail.id == Invoice.charges_id)
    #             joined_charge_details = True
    #         query = query.join(IntegerFieldAlias, IntegerFieldAlias.id == ChargeDetail.total_id)
    #         sort_column = IntegerFieldAlias.value

    #     else:  # Default to createdAt
    #         if not joined_invoice_media:
    #             query = query.join(InvoiceMediaAlias, InvoiceMediaAlias.id == Invoice.invoiceMedia_id)
    #             joined_invoice_media = True
    #         sort_column = InvoiceMediaAlias.createdAt

    #     # Apply sorting
    #     query = query.order_by(asc(sort_column) if sortDirection == 1 else desc(sort_column))

    #     # Print compiled query (for debugging)
    #     # print(query.compile(dialect=mysql.dialect(), compile_kwargs={"literal_binds": True}))

    #     # Total count query optimization
    #     total_query = query.with_only_columns(func.count()).order_by(None)
    #     total = await self.session.scalar(total_query)

    #     # Pagination
    #     paginated_query = query.offset(offset).limit(limit)
    #     results = (await self.session.execute(paginated_query)).scalars().all()

    #     # Format results
    #     data = []
    #     for invoice in results:
    #         data.append({
    #             "id": invoice.invoiceMedia_id,
    #             "invoiceNo": invoice.invoice_no.value if invoice.invoice_no else None,
    #             "vendor": invoice.supplier_details.name.value if invoice.supplier_details and invoice.supplier_details.name else None,
    #             "amount": invoice.charge_details.total.value if invoice.charge_details and invoice.charge_details.total else None,
    #             "date": invoice.date.value if invoice.date else None,
    #             "createdAt": invoice.invoice_media.createdAt if invoice.invoice_media else None,
    #             "status": int(bool(invoice.invoice_media.approved)) if invoice.invoice_media else 0
    #         })

    #     return {
    #         "data": data,
    #         "total": total,
    #         "page": page,
    #         "limit": limit,
    #         "message": "Data fetched successfully",
    #     }


    async def update_field_value(self,company_name:str,username:str, approvedForAll:bool,invoice_id: int,category: str, title: str, value: Union[str,float] | None, item_id: int | None,invoice_sequence):
        """
        Update a field value directly by looking up the field ID without using relationships.
        """

        if title=='serviceCharge':
            title='additionalCharges'
        elif title=='serviceChargeRate':
            title='additionalChargesPercentage'
        elif title=='roundOff':
            category='taxDetails'
        elif title=='conversion':
            category='charges'

        media_stmt = select(InvoiceMedia).where(InvoiceMedia.id == invoice_id)
        media_result = await self.session.execute(media_stmt)
        media = media_result.scalars().first()

        if not media:
            return None, "No invoice media found with this ID."

        invoice_stmt = select(Invoice).where(Invoice.invoiceMedia_id == media.id)
        invoice_result = await self.session.execute(invoice_stmt)
        invoice_result = invoice_result.scalars().all()
        invoice=invoice_result[invoice_sequence]

        if not invoice:
            return None, "No invoice found for this media ID."

        try:
            field_id = None

            if category == "items":
                if item_id is None:
                    return None, "Missing itemId for category 'items'"

                item_stmt = select(ItemDetail).where(
                    ItemDetail.id == item_id, ItemDetail.invoice_id == invoice.id
                )
                item_result = await self.session.execute(item_stmt)
                item = item_result.scalars().first()

                if not item:
                    return None, f"No item found with id {item_id}"

                field_id_attr = f"{title}_id"
                print(field_id_attr)
                if not hasattr(item, field_id_attr):
                    return None, f"Invalid field '{title}' for item."

                field_id = getattr(item, field_id_attr)
                print(field_id)

            elif category == "invoiceDetails":
                field_id_attr = f"{title}_id"
                if not hasattr(invoice, field_id_attr):
                    return None, f"Invalid field '{title}' for invoice details."

                field_id = getattr(invoice, field_id_attr)

            elif category == "supplierDetails":
                supplier_stmt = select(SupplierDetail).where(SupplierDetail.id == invoice.supplierDetails_id)

                supplier_result = await self.session.execute(supplier_stmt)
                supplier = supplier_result.scalars().first()

                if not supplier:
                    return None, "Supplier details not found."

                field_id_attr = f"{title}_id"
                if not hasattr(supplier, field_id_attr):
                    return None, f"Invalid field '{title}' for supplier details."

                field_id = getattr(supplier, field_id_attr)
                # if approvedForAll:
                #     await self.approve_for_same_supplier_name_field(invoice_id,field_id_attr,value,company_name,username)


            elif category == "buyerDetails":
                buyer_stmt = select(BuyerDetail).where(BuyerDetail.id == invoice.buyerDetails_id)
                buyer_result = await self.session.execute(buyer_stmt)
                buyer = buyer_result.scalars().first()

                if not buyer:
                    return None, "Buyer details not found."

                field_id_attr = f"{title}_id"
                if not hasattr(buyer, field_id_attr):
                    return None, f"Invalid field '{title}' for buyer details."

                field_id = getattr(buyer, field_id_attr)
                



            elif category == "consigneeDetails":
                consignee_stmt = select(ConsigneeDetail).where(ConsigneeDetail.id == invoice.consigneeDetails_id)
                consignee_result = await self.session.execute(consignee_stmt)
                consignee = consignee_result.scalars().first()

                if not consignee:
                    return None, "Consignee details not found."

                field_id_attr = f"{title}_id"
                if not hasattr(consignee, field_id_attr):
                    return None, f"Invalid field '{title}' for consignee details."

                field_id = getattr(consignee, field_id_attr)
                
            elif category == "companyBankDetails":
                bank_stmt = select(CompanyBankDetail).where(CompanyBankDetail.id == invoice.companyBankDetails_id)
                bank_result = await self.session.execute(bank_stmt)
                bank = bank_result.scalars().first()

                if not bank:
                    return None, "Company bank details not found."

                field_id_attr = f"{title}_id"
                if not hasattr(bank, field_id_attr):
                    return None, f"Invalid field '{title}' for company bank details."

                field_id = getattr(bank, field_id_attr)

            elif category == "charges":
                charges_stmt = select(ChargeDetail).where(ChargeDetail.id == invoice.charges_id)
                charges_result = await self.session.execute(charges_stmt)
                charges = charges_result.scalars().first()

                if not charges:
                    return None, "Charge details not found."

                field_id_attr = f"{title}_id"
                if not hasattr(charges, field_id_attr):
                    return None, f"Invalid field '{title}' for charges."

                field_id = getattr(charges, field_id_attr)
                print(field_id)

            elif category == "taxDetails":
                tax_stmt = select(TaxDetail).where(TaxDetail.id == invoice.taxDetails_id)
                tax_result = await self.session.execute(tax_stmt)
                tax = tax_result.scalars().first()

                if not tax:
                    return None, "Tax details not found."
                title=self.converted_keyword.get(title,title)
                field_id_attr = f"{title}_id"
                if title=='roundOff':
                    title='roundoff'
                    field_id_attr ='roundoff_id'
                

                if not hasattr(tax, field_id_attr):
                    return None, f"Invalid field '{title}' for tax details."

                field_id = getattr(tax, field_id_attr)

            else:
                return None, f"Invalid category: {category}"

           # Adjust import as needed

            if field_id is not None:
                if title in self.integer_fields:
                    field_stmt = select(FieldIntegerDetail).where(FieldIntegerDetail.id == field_id)
                    field_result = await self.session.execute(field_stmt)
                    field_detail = field_result.scalars().first()

                    if not field_detail:
                        return None, f"Integer field detail not found for ID: {field_id}"

                    try:
                        field_detail.value = float(value) if value is not None else None
                    except ValueError:
                        return None, f"Invalid integer value: {value}"

                else:
                    field_stmt = select(FieldDetail).where(FieldDetail.id == field_id)
                    field_result = await self.session.execute(field_stmt)
                    field_detail = field_result.scalars().first()

                    if not field_detail:
                        return None, f"Field detail not found for ID: {field_id}"

                    # Normalize date-like values before saving
                    if isinstance(value, str) and "date" in title.lower():
                        normalized = self._normalize_date_string(value)
                        value = normalized or value
                    field_detail.value = value

                field_detail.confidenceScore = 1.0
                field_detail.approved = True

                self.session.add(field_detail)
                await self.session.commit()

                return field_detail, None


            return None, "Could not find field to update."

        except Exception as e:
            await self.session.rollback()
            return None, f"Error updating field: {str(e)}"



    async def change_processing_status(self,invoice_id:int,value:int):
        #  print(f'i am doing {value} for this {invoice_id}')
         existing_entry = await self.session.execute(
            select(InvoiceMedia).where(InvoiceMedia.id == invoice_id)
        )
         invoice_obj=existing_entry.scalars().first()
         invoice_obj.status=value
         self.session.add(invoice_obj)
         await self.session.commit()

         
    async def add_unprocessed_file(self,invoice:InvoiceMedia,message:str):
        if invoice.type=="image":
            file_name=clean_filename(invoice.mediaUrl)
            print(file_name)
            
            date_only = invoice.createdAt.date().isoformat()
            unprocessed_file=DeletedFile(fileUrl=file_name,user_company=invoice.user_company,date=date_only,message=message)
            self.session.add(unprocessed_file)
            await self.session.commit()
        else:
            file_name=clean_filename(invoice.fileUrl)
            date_only = invoice.createdAt.date().isoformat()
            print('this is file that  deleted Due to Error')
            print(message)
            unprocessed_file=DeletedFile(fileUrl=file_name,user_company=invoice.user_company,date=date_only,message=message)
            self.session.add(unprocessed_file)
            await self.session.commit()


    async def get_unprocessed_files(self,company_id):
        deleted_files=await self.session.execute(select(DeletedFile).where(DeletedFile.user_company==company_id))
        return deleted_files.scalars().all()
    

#     async def approve_for_all_supplier(self,field_name,value:str,company_name:str,username:str):
#             print(username)
#             fd=aliased(FieldDetail)
#             sd=aliased(SupplierDetail)
#             im=aliased(InvoiceMedia)
#             user_session=UserCRUD(self.session)
#             user=await user_session.get_by_email(username)
#             print(user)
#             user_company=await user_session.get_company_id(company_name,user.id)
#             stmt = (
#     select(fd.id)
#     .join(sd, getattr(sd, field_name) == fd.id)
#     .join(im, fd.invoicemedia_id == im.id)
#     .where(im.user_company == user_company.id)
# )
#             result = await self.session.execute(stmt)
#             fd_ids = result.scalars().all()
#             if fd_ids:
#                 await self.session.execute(
#                     update(FieldDetail)
#                     .where(FieldDetail.id.in_(fd_ids))
#                     .values(value=value)
#                 )
  


            # await self.session.commit()

    async def approve_for_same_supplier_name_field(
    self,
    invoice_id: int,
    field_name: str,  # Example: "address_id"
    new_value: str,
    user_company_id: int,
    username:str
):
        fd = aliased(FieldDetail)
        sd = aliased(SupplierDetail)
        inv = aliased(Invoice)
        im = aliased(InvoiceMedia)
        print(invoice_id)

        # Step 1: Get supplier name value for the given invoice
        # First get supplierDetails_id
        invoice_obj = await self.session.get(Invoice, invoice_id)
        if not invoice_obj:
            raise ValueError("Invoice not found")

        supplier_detail_id = invoice_obj.supplierDetails_id
        supplier_detail = await self.session.get(SupplierDetail, supplier_detail_id)
        if not supplier_detail:
            raise ValueError("Supplier detail not found")

        name_field_id = supplier_detail.name_id
        name_field = await self.session.get(FieldDetail, name_field_id)
        if not name_field:
            raise ValueError("Supplier name field not found")

        supplier_name_value = name_field.value

        # Step 2: Update only fields for suppliers having same name
        stmt = (
            update(fd)
            .where(fd.id == getattr(sd, field_name))  # Dynamic field: address_id, email_id, etc.
            .where(sd.name_id == FieldDetail.id)
            .where(FieldDetail.value == supplier_name_value)
            .where(sd.id == inv.supplierDetails_id)
            .where(inv.invoiceMedia_id == im.id)
            .where(im.user_company == user_company_id)
            .values(value=new_value, approved=True)
            .execution_options(synchronize_session="fetch")
        )

        await self.session.execute(stmt)
        await self.session.commit()
    async def get_prev_next_id(
        self,
        target_invoice_id:int,
        company: str,
        username: str,
        sortKey: Optional[str] = "createdAt",
        sortDirection: Optional[int] = 1,
        search: Optional[str] = None,
        status: Optional[int] = 2,
        
    ):
        user_crud = UserCRUD(self.session)
        user = await user_crud.get_by_email(username)
        company_crud = UserCRUD(self.session)
        company_obj = await company_crud.get_by_name(company, user.id)

        InvoiceMediaAlias = aliased(InvoiceMedia, name="invoice_media_alias")
        SupplierDetailAlias = aliased(SupplierDetail, name="supplier_detail_alias")
        NameFieldAlias = aliased(FieldDetail, name="name_field_alias")  
        InvoiceNoFieldAlias = aliased(FieldDetail, name="invoice_no_field_alias")
        InvoiceNoFieldAlias2 = aliased(FieldDetail, name="invoice_no_field_alias2")
        IntegerFieldAlias = aliased(FieldIntegerDetail, name="integer_name_field")
        search_available=False

        data = []

        
        # if status == 3:
        #     result = await self.session.execute(
        #         select(InvoiceMedia).where(
        #             InvoiceMedia.is_stored == 2,
        #             InvoiceMedia.user == user.id,
        #             InvoiceMedia.user_company == company_obj.id
        #         )
        #     )
        #     invoice_media_list = result.scalars().all()
        #     total = len(invoice_media_list)
        query = select(Invoice).options(
        joinedload(Invoice.supplier_details),
        joinedload(Invoice.charge_details),
        joinedload(Invoice.invoice_media),
    ).where(
        Invoice.invoice_media.has(
            is_stored=1,
            user=user.id,
            user_company=company_obj.id
        )
    )
        # query = query.distinct(Invoice.invoiceMedia_id)

        joined_invoice_media = joined_supplier_details = joined_name_field = joined_invoice_no_field = False
        print(query)

        if status != 2:
            query = query.join(InvoiceMediaAlias, InvoiceMediaAlias.id == Invoice.invoiceMedia_id)
            query = query.filter(InvoiceMediaAlias.approved == status)
            joined_invoice_media = True

        if search:
            search_pattern = f"%{search.lower()}%"
            search_available=True

            if not joined_supplier_details:
                query = query.join(SupplierDetailAlias, SupplierDetailAlias.id == Invoice.supplierDetails_id)
                joined_supplier_details = True

            query = query.join(NameFieldAlias, NameFieldAlias.id == SupplierDetailAlias.name_id)
            query = query.join(InvoiceNoFieldAlias, InvoiceNoFieldAlias.id == Invoice.invoiceNo_id)
            joined_name_field = True
            joined_invoice_no_field = True

            query = query.filter(
                or_(
                    func.lower(NameFieldAlias.value).like(search_pattern),
                    func.lower(InvoiceNoFieldAlias.value).like(search_pattern)
                )
            )

        sort_column = Invoice.id
        if sortKey == "vendor":
            if not joined_supplier_details:
                query = query.join(SupplierDetailAlias, SupplierDetailAlias.id == Invoice.supplierDetails_id)
            if not joined_name_field:
                query = query.join(NameFieldAlias, NameFieldAlias.id == SupplierDetailAlias.name_id)
            sort_column = NameFieldAlias.value

        elif sortKey == "invoiceNo":
            query = query.join(InvoiceNoFieldAlias2, InvoiceNoFieldAlias2.id == Invoice.invoiceNo_id)
            sort_column = InvoiceNoFieldAlias2.value

        elif sortKey == "createdAt":
            if not joined_invoice_media:
                query = query.join(InvoiceMediaAlias, InvoiceMediaAlias.id == Invoice.invoiceMedia_id)
            sort_column = InvoiceMediaAlias.createdAt

        elif sortKey == "amount":
            print('i am in amount')
            
            query = query.join(ChargeDetail, ChargeDetail.id == Invoice.charges_id)
            query = query.join(IntegerFieldAlias, IntegerFieldAlias.id == ChargeDetail.total_id)
            sort_column = IntegerFieldAlias.value
        print(sortKey)
        print('sortcolumn')
        print(sort_column)
        query = query.order_by(asc(sort_column) if sortDirection == 1 else desc(sort_column))
        results = (await self.session.execute(query)).scalars().all()
        media_id_list = [invoice.invoiceMedia_id for invoice in results]
        print('invoice')
        for invoices in media_id_list:
            print(invoices)
        print('end invoice')

        target_index = next((i for i, invoice in enumerate(results) if invoice.invoiceMedia_id == target_invoice_id), None)

        # if target_index is None:
        #     return [None, None]

        # if sortDirection == 1:
        prev_id = results[target_index - 1].invoiceMedia_id if target_index > 0 else None
        next_id = results[target_index + 1].invoiceMedia_id if target_index < len(results) - 1 else None
        # else:
        #     # Reverse interpretation when descending
        #     next_id = results[target_index - 1].invoiceMedia_id if target_index > 0 else None
        #     prev_id = results[target_index + 1].invoiceMedia_id if target_index < len(results) - 1 else None


        # else:


            
        # next_id = media_id_list[idx - 1] if idx > 0 else None
        # prev_id = media_id_list[idx + 1] if idx < len(media_id_list) - 1 else None


        
               # Prepare base query (before order_by)
        # print(sortKey)
        # base_query = query

        # # Previous invoice: get the one just before the current
        # prev_query = base_query.where(Invoice.invoiceMedia_id < target_invoice_id)
        # prev_query = prev_query.order_by(desc(Invoice.invoiceMedia_id)).limit(1)
        # prev_result = await self.session.execute(prev_query)
        # prev_invoice = prev_result.scalar()
        # prev_id = prev_invoice.invoiceMedia_id if prev_invoice else None

        # # Next invoice: get the one just after the current
        # next_query = base_query.where(Invoice.invoiceMedia_id > target_invoice_id)
        # next_query = next_query.order_by(asc(Invoice.invoiceMedia_id)).limit(1)
        # next_result = await self.session.execute(next_query)
        # next_invoice = next_result.scalar()
        # next_id = next_invoice.invoiceMedia_id if next_invoice else None

            # data_invoices=[]
        # for invoice in results:
        #     invoice_no = await self.session.get(FieldDetail, invoice.invoiceNo_id)
        #     data_invoices.append(invoice_no)
        # prev_id=None
        # next_id=None
        # for invoice in data_invoices:
        #     if taregt_invoice_id>invoice and prev_id<invoice:
        #         prev_id=invoice
        #     if taregt_invoice_id<invoice and next_id>invoice:
        #         next_id=invoice
        print('pages')
        print(prev_id)
        print(next_id)
        return [prev_id,next_id]
    async def get_invoice_summaries(self, user_id: str, company_id: str):
        try:
            stmt = (
                select(Invoice)
                .join(InvoiceMedia, Invoice.invoiceMedia_id == InvoiceMedia.id)
                .where(
                    InvoiceMedia.user == user_id,
                    InvoiceMedia.user_company == company_id
                )
                .order_by(Invoice.id)
            )
            result = await self.session.execute(stmt)
            invoices = result.scalars().all()

            summaries = []

            for invoice in invoices:
                # Get invoice number
                invoice_no = await self.session.scalar(select(FieldDetail.value).where(FieldDetail.id == invoice.invoiceNo_id))
                
                # Get invoice date
                invoice_date = await self.session.scalar(select(FieldDetail.value).where(FieldDetail.id == invoice.date_id))
                
                # Get supplier name
                supplier_id = invoice.supplierDetails_id
                supplier_name_id = await self.session.scalar(select(SupplierDetail.name_id).where(SupplierDetail.id == supplier_id))
                supplier_name = await self.session.scalar(select(FieldDetail.value).where(FieldDetail.id == supplier_name_id))
                
                # Get total amount
                charges_id = invoice.charges_id
                total_id = await self.session.scalar(select(ChargeDetail.total_id).where(ChargeDetail.id == charges_id))
                total_amount = await self.session.scalar(select(FieldIntegerDetail.value).where(FieldIntegerDetail.id == total_id))

                # Get bank account number
                bank_id = invoice.companyBankDetails_id
                account_no_id = await self.session.scalar(select(CompanyBankDetail.accountNo_id).where(CompanyBankDetail.id == bank_id))
                bank_account_no = await self.session.scalar(select(FieldDetail.value).where(FieldDetail.id == account_no_id))

                summaries.append({
                    "invoice_id": invoice.id,
                    "invoice_number": invoice_no,
                    "supplier_name": supplier_name,
                    "invoice_date": invoice_date,
                    "total_amount": total_amount,
                    "bank_account_no": bank_account_no,
                })

            return summaries

        except Exception as e:
            print(f"Error: {e}")
            return []   
            
            




         
        
