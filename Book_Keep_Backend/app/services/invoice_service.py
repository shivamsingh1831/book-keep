# app/services/invoice_service.py
from fastapi import UploadFile, File
from app.crud.invoice import InvoiceCRUD
from app.crud.user import UserCRUD
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from typing import List, Optional,Union,Callable,Awaitable
from app.core.config import settings
import os
from datetime import datetime
import json
import zipfile
from io import BytesIO
import io
import os
from collections import defaultdict
from datetime import date

from fastapi import UploadFile, File, status
from fastapi.responses import JSONResponse
from typing import List
from pathlib import Path

from app.utils.file_operations import delete_invoice_media
from app.utils.invoice_util import text_extraction,text_mapping,update_confidence_scores
from app.schemas.invoice_schema import (InvoiceDelete,InvoiceApprovalRequest,
                                        TallySchema,Listschema,delete
)
from app.models.invoices import FieldDetail
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from app.messages import message
from app.constants import FILE_TYPES,Ocrtype

from app.utils.tally_utils import (
    create_ledger_purchase, create_cgst_ledger, create_sgst_ledger, create_igst_ledger,
    create_shipping_ledger, create_stockitem, create_voucher_purchase,
    escape_special_characters_in_json, validate_invoice_data,create_ledger_sale,create_voucher_sales
)
# from app.utils.tally_util import (
#     create_ledger_purchase, create_cgst_ledger, create_sgst_ledger, create_igst_ledger,
#     create_shipping_ledger, create_stockitem, create_voucher_purchase,
#     escape_special_characters_in_json, validate_invoice_data
# )

class InvoiceService:
    def __init__(self, crud: InvoiceCRUD):
        self.crud = crud
        self.ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".pdf"}

    async def delete_invoice(self, invoice_id: delete):
        invoice_id=invoice_id.invoiceId
        invoice=await self.crud.get_invoice_media_by_id(invoice_id)
        if not invoice:
            # raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail={message.MESSAGE:message.INVOICE_NOT_FOUND})
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_NOT_FOUND}
                )
        
        deleted = await self.crud.delete_invoice_media(invoice_id)
        await self.crud.delete_field_detail(invoice_id)
        
            
        await delete_invoice_media(invoice,invoice.type)
        if not deleted:
            # raise HTTPException(
            #     status_code=status.HTTP_404_NOT_FOUND,
            #     detail=message.INVOICE_NOT_FOUND
            # )
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_NOT_FOUND}
                )
        return {message.MESSAGE: message.INVOICE_DELETED}

    async def list_invoices(self, company:str,
                            username:str,
                            status: Optional[int] = 2,
                            search: Optional[str] = None,
                            sortkey: Optional[str] = "createdAt",
                            sortdirection: Optional[int] = 1,
                            page: Optional[int] = 1,
                            limit: Optional[int] = 5,):
        # print("Sort Service:", sortkey)

        invoices = await self.crud.get_invoices_list(company,username,page, limit,sortkey,sortdirection,search,status)
        return invoices

    # async def save_invoice(self, company,username:str,file_type: str, files: List[UploadFile] = File(...)):
    # # Validate file type
    #     if file_type != FILE_TYPES.IMAGE and file_type!=FILE_TYPES.PDF:
    #         # raise HTTPException(
    #         #     status_code=status.HTTP_406_NOT_ACCEPTABLE,
    #         #     detail=message.INVALID_FILE_FORMAT
    #         # )
    #         return JSONResponse(
    #             status_code=status.HTTP_404_NOT_FOUND,
    #             content={"message": message.INVALID_FILE_FORMAT}
    #             )
    #     for file in files:
    #         content_type = file.content_type
    #         filename_parts = file.filename.split('.')
    #         timestamp = datetime.now().strftime("%Y%m%d%H%M%S")  

    #         file.filename = f"{filename_parts[0]}_{timestamp}.{filename_parts[1]}"
    #         # print(file.filename)

    #         # Check if the file is an image
    #         if content_type.startswith("image/"):
    #             # Save the image file to the specified folder
    #             file_path = os.path.join(settings.MEDIA_ROOT, file.filename)
                
    #             # Write the content of the file to disk
    #             try:
    #                 with open(file_path, "wb") as f:
    #                     content = await file.read()
    #                     f.write(content)
    #             except Exception as e:
    #                 # raise HTTPException(
    #                 #     status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    #                 #     detail=f"{message.ERROR_SAVING_FILE}: {str(e)}"
    #                 # )
    #                 return JSONResponse(
    #                     status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    #                     content={"message": message.ERROR_SAVING_FILE}
    #                     )
    #             # Assuming `create_invoice_media` is creating an entry in the database for the saved file
    #             invoice = await self.crud.create_invoice_media(company,username,media_url=file.filename, file_type=file_type)
                
    #             return {
    #                 "message": message.DATA_SAVED,
    #                 "data": {"filePath": f"/{settings.MEDIA_URL}{invoice.mediaUrl}", "invoiceId": invoice.id, "fileType": invoice.type}
    #             }

    #         # Check if the file is a PDF
    #         elif content_type == "application/pdf":
    #             file_path = os.path.join(settings.MEDIA_ROOT, file.filename)
                
    #             # Write the content of the PDF to disk
    #             try:
    #                 with open(file_path, "wb") as f:
    #                     content = await file.read()
    #                     f.write(content)
    #             except Exception as e:
    #                 # raise HTTPException(
    #                 #     status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    #                 #     detail=f"{message.ERROR_SAVING_FILE}: {str(e)}"
    #                 # )
    #                 return JSONResponse(
    #                     status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    #                     content={"message": message.ERROR_SAVING_FILE}
    #                     )
    #             # Assuming `create_invoice_media` is creating an entry in the database for the saved file
                
    #             invoice = await self.crud.create_invoice_media(company,username,media_url=file.filename, file_type=file_type)
    #             return {
    #                 "message": message.DATA_SAVED,
    #                 "data": {"filePath": f"/{settings.MEDIA_URL}{invoice.fileUrl}", "invoiceId": invoice.id, "fileType": invoice.type}
    #             }

    #     # If file format is not image or pdf
    #     # raise HTTPException(
    #     #     status_code=status.HTTP_400_BAD_REQUEST,
    #     #     detail=message.ERROR_OCCURED
    #     # )
    #     return JSONResponse(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         content={"message": message.ERROR_OCCURED}
    #         )




    # async def save_invoice(self, company, username: str, file_type: str, files: List[UploadFile] = File(...)):
    #     if file_type not in [FILE_TYPES.IMAGE, FILE_TYPES.PDF]:
    #         return JSONResponse(
    #             status_code=status.HTTP_406_NOT_ACCEPTABLE,
    #             content={"message": message.INVALID_FILE_FORMAT}
    #         )

    #     all_invoices = []

    #     for file in files:
    #         ext = Path(file.filename).suffix.lower()
    #         print(ext)
    #         content_type = file.content_type
    #         if not (content_type.startswith("image/") or content_type == "application/pdf"):
    #             continue

    #         timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    #         filename_parts = file.filename.split(".")
    #         new_filename = f"{filename_parts[0]}_{timestamp}.{filename_parts[1]}"
    #         file_path = os.path.join(settings.MEDIA_ROOT, new_filename)

    #         try:
    #             with open(file_path, "wb") as f:
    #                 content = await file.read()
    #                 f.write(content)
    #         except Exception:
    #             return JSONResponse(
    #                 status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    #                 content={"message": message.ERROR_SAVING_FILE}
    #             )
    #         if ext=='.pdf':
    #             invoice = await self.crud.create_invoice_media(
    #                 company, username, media_url=new_filename, file_type='pdf'
    #             )
    #             all_invoices.append( invoice.id
              
    #         )
    #         else:
    #             invoice = await self.crud.create_invoice_media(
    #                 company, username, media_url=new_filename, file_type="image"
    #             )
    #             all_invoices.append( invoice.id)


          

          

    #     return all_invoices


    async def save_invoice(self, company, username: str, files: List[UploadFile] = File(...)):
        # if file_type not in [FILE_TYPES.IMAGE, FILE_TYPES.PDF]:
        #     return JSONResponse(
        #         status_code=status.HTTP_406_NOT_ACCEPTABLE,
        #         content={"message": message.INVALID_FILE_FORMAT}
        #     )

        all_invoices = []

        for file in files:
            ext = Path(file.filename).suffix.lower()
            print(f"Processing file: {file.filename} (ext: {ext})")
            content_type = file.content_type

            
            if ext == ".zip":
                zip_content = await file.read()
                try:
                    with zipfile.ZipFile(BytesIO(zip_content)) as zip_ref:
                        for zip_info in zip_ref.infolist():
                            inner_ext = Path(zip_info.filename).suffix.lower()
                            if inner_ext not in [".pdf", ".jpg", ".jpeg", ".png", ".tiff", ".bmp"]:
                                
                                continue  

                            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                            new_filename = f"{Path(zip_info.filename).stem}_{timestamp}{inner_ext}"
                            file_path = os.path.join(settings.MEDIA_ROOT, new_filename)

                            with open(file_path, "wb") as f:
                                f.write(zip_ref.read(zip_info.filename))

                            invoice = await self.crud.create_invoice_media(
                                company, username, media_url=new_filename,
                                file_type="pdf" if inner_ext == ".pdf" else "image"
                            )
                            all_invoices.append(invoice.id)
                except zipfile.BadZipFile:
                    return JSONResponse(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        content={"message": "Invalid ZIP file"}
                    )
                continue 

        
            if not (content_type.startswith("image/") or content_type == "application/pdf") and ext not in self.ALLOWED_EXTENSIONS:
                continue
            inner_ext=Path(file.filename).suffix.lower()
            print(inner_ext)
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            filename_parts = file.filename.split(".")
            inner_ext=inner_ext.removeprefix('.')
            new_filename = f"{filename_parts[0]}_{timestamp}.{inner_ext}"
            file_path = os.path.join(settings.MEDIA_ROOT, new_filename)

            try:
                with open(file_path, "wb") as f:
                    content = await file.read()
                    f.write(content)
            except Exception:
                return JSONResponse(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    content={"message": message.ERROR_SAVING_FILE}
                )

            invoice = await self.crud.create_invoice_media(
                company, username, media_url=new_filename,
                file_type="pdf" if ext == ".pdf" else "image"
            )
            all_invoices.append(invoice.id)

        return all_invoices                                                                                                                                       


    async def process_invoice(self, invoice_id: int, file_type: str,sid:str,emit_callback: Callable[[str, str, int], Awaitable[None]]):
        invoice = await self.crud.get_invoice_media_by_id(invoice_id)
        if not invoice:
            # raise HTTPException(
            #     status_code=status.HTTP_404_NOT_FOUND,
            #     detail=message.INVOICE_NOT_FOUND
            # )
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_NOT_FOUND}
                )
        if file_type !=FILE_TYPES.IMAGE and file_type!=FILE_TYPES.PDF:
            await self.crud.delete_invoice_media(invoice_id)
            # raise HTTPException(
            #     status_code=status.HTTP_406_NOT_ACCEPTABLE,
            #     detail=message.INVALID_FILE_FORMAT
            # )
            return JSONResponse(
                status_code=status.HTTP_406_NOT_ACCEPTABLE,
                content={"message": message.INVALID_FILE_FORMAT}
                )
        # Simulate OCR and mapping logic
        await emit_callback(sid,"0",invoice_id)
        try:
            if file_type==FILE_TYPES.IMAGE:
                (ocr_data_without_confidence,ocr_data_with_confidence)=await text_extraction(invoice.mediaUrl,file_type)

            else:
                 (ocr_data_without_confidence,ocr_data_with_confidence)=await text_extraction(invoice.fileUrl,file_type)
            await emit_callback(sid,"20",invoice_id)
                
            if not ocr_data_with_confidence:
                await delete_invoice_media(invoice,invoice.type)
                await self.crud.delete_invoice_media(invoice_id)
                # raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail={"message":message.ERROR_OCR})
                return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message.ERROR_OCR}
                )
            mapped_data=await text_mapping(ocr_data_without_confidence)
            await emit_callback(sid,"60",invoice_id)
            mapped_data_with_scores=update_confidence_scores(mapped_data,ocr_data_with_confidence)
            await emit_callback(sid,"70",invoice_id)

            # invoice_number = mapped_data_with_scores["invoiceDetails"]["invoiceNo"]["value"]
            # supplier_name = mapped_data_with_scores["supplierDetails"]["name"]["value"]
            # if await self.crud.get_invoice_by_number_and_supplier(invoice_number,supplier_name)==True:
            #     print(invoice_number)
            #     print(supplier_name)
                
            #     await delete_invoice_media(invoice,invoice.type)
            #     await self.crud.delete_invoice_media(invoice_id)
            
            #     return  JSONResponse(status_code=status.HTTP_400_BAD_REQUEST,content={"message": message.DUPLICATE_INVOICE})
            is_stored=await self.crud.store_data_from_json(mapped_data_with_scores,invoice,False)
            await emit_callback(sid,"85",invoice_id)
            await emit_callback(sid,"100",invoice_id)
            return await self.crud.get_invoice_details1(invoice_id)
            
        
        except Exception as e:
            # print(e)
            # raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail={"message":message.ERROR_IMAGE})
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message.ERROR_IMAGE}
                )

    async def delete_invoice_data(self, invoice_id: InvoiceDelete):

        
        if invoice_id.invoiceId is not None:
            
            deleted1=await self.crud.delete_invoice_data_not_media(invoice_id.invoiceId)
            deleted = await self.crud.delete_invoice_data(invoice_id.invoiceId)
            await self.crud.delete_field_detail(invoice_id.invoiceId)
            

            if not deleted:
                return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_NOT_FOUND}
                )
            return {"message":message.INVOICE_DELETED}
        else:
            for id in invoice_id.invoiceIds:

                deleted1=await self.crud.delete_invoice_data_not_media(id)
                deleted = await self.crud.delete_invoice_data(id)
                await self.crud.delete_field_detail(id)
                
                if not deleted:
                #     raise HTTPException(
                #     status_code=status.HTTP_404_NOT_FOUND,
                #     detail={"message":message.INVOICE_NOT_FOUND}
                # )
                    return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_NOT_FOUND}
                )
        return {"message": message.INVOICE_DELETED}

       
       
    
    # async def approve_invoice(self, invoice_id: int, is_approved: bool):
    #     invoice = await self.crud.approve_invoice(invoice_id, is_approved)
    #     if not invoice:
    #         raise HTTPException(
    #             status_code=status.HTTP_404_NOT_FOUND,
    #             detail="Invoice not found"
    #         )
    #     return {"message": "Invoice approval status updated successfully", "data": invoice}

    async def update_invoice_field(self, invoice_id: int, field: str, value: str):
        updated_invoice = await self.crud.update_invoice_field(invoice_id, field, value)
        if not updated_invoice:
            # raise HTTPException(
            #     status_code=status.HTTP_404_NOT_FOUND,
            #     detail=message.INVOICE_NOT_FOUND
            # )
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_NOT_FOUND}
                )
        return {"message":message.INVOICE_UPDATED, "data": updated_invoice}

    async def export_to_tally(self, invoice_id: int):
        invoice = await self.crud.get_invoice_media_by_id(invoice_id)
        if not invoice:
            # raise HTTPException(
            #     status_code=status.HTTP_404_NOT_FOUND,
            #     detail=message.INVOICE_NOT_FOUND
            # )
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_NOT_FOUND}
                )
        # Simulate exporting logic
        return {"message":message.INVOICE_EXPORTED, "data": {"invoiceId": invoice_id}}

    async def   edit_invoice(self, invoice_id: int,
        username:str,
        company: str,

        sTatus: Optional[int] = 2,
        search: Optional[str] = None,
        sortKey: Optional[str] = "createdAt",
        sortDirection: Optional[int] = 1,
        invoice_sequence:Optional[int]=0,
       ):
        # ,username:str,company: str,
        # sTatus: Optional[int] = 2,
        # search: Optional[str] = None,
        # sortKey: Optional[str] = "createdAt",
        # sortDirection: Optional[int] = 1
            # print(invoice_id)
        # print(type(invoice_id))
        invoice = await self.crud.get_invoice_media_by_id(invoice_id)
        # invoices=await self.crud.get_prev_next_id(invoice_id)
        
        
        


        
        if not invoice:
            # raise HTTPException(
            #     status_code=status.HTTP_404_NOT_FOUND,
            #     detail=message.INVOICE_NOT_FOUND
            # )
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_NOT_FOUND}
                )
        return await self.crud.get_invoice_details(invoice_id,username,company,sTatus,search,sortKey,sortDirection,invoice_sequence)
    # ,company,username,sTatus,search,sortKey,sortDirection
        # data['prevId']=invoices[0]
        # data['nextId']=invoices[1]
        # return JSONResponse(
        #         status_code=status.HTTP_200_OK,
        #         content={"message": data}
        #         )
        # return {"message": "Invoice fetched successfully", "data": invoice}



    async def approve_invoice(self,payload:InvoiceApprovalRequest):
        invoice_id = payload.invoiceId
        is_approved = payload.isApproved
        updated_data = payload.data
        media_object = await self.crud.get_invoice_media_by_id(invoice_id)
        if not media_object:
            # raise HTTPException(
            #     status_code=status.HTTP_400_BAD_REQUEST,
            #     detail=message.INVALID_INVOICE
            # )
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message.INVALID_INVOICE}
                )
        # invoice_object=await self.crud.get_invoice_details(invoice_id)
        # if invoice_object:
        await self.crud.delete_field_detail(invoice_id)
        await self.crud.delete_invoice_data_not_media(invoice_id)
        is_stored=await self.crud.store_data_from_json(updated_data,media_object,is_approved)
        if is_stored:
            await self.crud.approve_invoice(media_object.id,is_approved,1)
            return {'message':message.INVOICE_SAVED}
        # raise HTTPException(
        #     status_code=status.HTTP_400_BAD_REQUEST,
        #     detail=message.ERROR_SUBMITTING
        # )
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": message.ERROR_SUBMITTING}
            )



    async def export_to_json(self, invoice_id: InvoiceDelete) -> str:
        # media_instance = await self.crud.get_invoice_media_by_id(invoice_id)
        # if not media_instance or not media_instance.invoice:
        #     raise HTTPException(status_code=404, detail="Invoice or Media not found")

        # invoice_obj = await self.crud.get_
        download_links = []
        if invoice_id.invoiceId is not None:
            json_obj = await self.crud.get_invoice_json_details(invoice_id.invoiceId)
            if json_obj is None:
                return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": message.INVOICE_MEDIA_NOT_FOUND}
                )
            
            filename = f"invoice_{invoice_id.invoiceId}_{datetime.now().strftime('%Y%m%d%H%M%S')}.json"
            invoices_dir = os.path.join(settings.MEDIA_ROOT, 'invoices')
            os.makedirs(invoices_dir, exist_ok=True)

            file_path = os.path.join(invoices_dir, filename)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(json_obj, f, indent=4)

            download_url = f"{settings.hosted_api_url}/{settings.MEDIA_URL}invoices/{filename}"
            download_links.append({
                      "invoiceId": invoice_id.invoiceId,
                      "downloadUrl": download_url
                  })
            return download_links
        else:
            for invoices in invoice_id.invoiceIds:
                # print('i am in invoiceids')
                json_obj = await self.crud.get_invoice_json_details(invoices)
                if json_obj is None:
                    return JSONResponse(
                    status_code=status.HTTP_404_NOT_FOUND,
                    content={"message": message.INVOICE_MEDIA_NOT_FOUND}
                    )
                filename = f"invoice_{invoices}_{datetime.now().strftime('%Y%m%d%H%M%S')}.json"
                invoices_dir = os.path.join(settings.MEDIA_ROOT, 'invoices')
                os.makedirs(invoices_dir, exist_ok=True)

                file_path = os.path.join(invoices_dir, filename)
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(json_obj, f, indent=4)

                download_url = f"{settings.hosted_api_url}/{settings.MEDIA_URL}invoices/{filename}"
                download_links.append({
                            "invoiceId": invoices,
                            "downloadUrl": download_url
                        })
            return download_links
    
    
    async def update_field(self,company_name:str,username:str, approvedForAll:bool,invoice_id: int, category: str, title: str, value: Union[str,float] | None, item_id: int | None,invoice_sequence):
        field, error = await self.crud.update_field_value(company_name,username,approvedForAll,invoice_id, category, title, value, item_id,invoice_sequence)
        if error:
            # raise HTTPException(status_code=400, detail=error)
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": error}
                )
        return {"message": message.FIELD_UPDATED}


        




    # async def export_invoice_to_tally(self,request: TallySchema):
    #     # print('this my tally url ')
    #     # print(settings.tally_url)
        
    #     # company_name = "Chicmic Studios"
    #     media_id = request.invoiceId

    #     media_instance = await self.crud.get_invoice_media_by_id(media_id)
    #     # if media_instance.exportedToTally:
    #     #     raise HTTPException(status_code=400, detail="This Invoice is already Exported to Tally")

        
    #     data = await self.crud.get_invoice_json_details(media_id)
    #     if data is None:
    #         return JSONResponse(
    #             status_code=status.HTTP_404_NOT_FOUND,
    #             content={"message": message.INVOICE_MEDIA_NOT_FOUND}
    #             )
    #     # data=json.dumps(data)
    #     # print(data)


    #     errors = validate_invoice_data(data)
    #     if errors:
    #         return JSONResponse(status_code=400, content={"message": f"Field is missing: {errors[0]}"})

    #     data = escape_special_characters_in_json(data)
    #     supplier_details = data["supplierDetails"]
    #     voucher_type = self.identify_transaction_type(data, TallySchema.company_name)

    #     tax_details = data.get("taxDetails", {})
    #     if tax_details.get("cgstRate") is not None:
    #        await  create_cgst_ledger(tax_details, company_name, settings.tally_url)
    #     if tax_details.get("sgstRate") is not None:
    #         await create_sgst_ledger(tax_details, company_name, settings.tally_url)
    #     if tax_details.get("igstRate") is not None:
    #         await create_igst_ledger(tax_details, company_name, settings.tally_url)

    #     if data.get("charges", {}).get("shipping") is not None:
    #         await create_shipping_ledger(data, company_name, settings.tally_url)

    #     for item in data.get("items", []):
    #         await create_stockitem(item, company_name, settings.tally_url)

    #     await create_ledger_purchase(supplier_details, company_name, settings.tally_url)
    #     result = await create_voucher_purchase(data, company_name, settings.tally_url)

    #     # if result.get("status") in ["exception", "ignored"]:
    #     #     return JSONResponse(status_code=400, content={"message": "Invoice is not added in Tally"})

    #     # media_instance.exportedToTally = True
    #     # await media_instance.save()

    #     return {"message": message.INVOICE_ADDED_TALLY}

    # def identify_transaction_type(self,data: dict, company_name: str) -> str:
    #     if data.get("supplierDetails", {}).get("name") == company_name:
    #         return "purchase"
    #     elif data.get("buyerDetails", {}).get("name") == company_name:
    #         return "sale"
    #     return "unknown"




    async def export_invoice_to_tally(self,request: TallySchema):
 
        results={}
        if request.invoiceId:
            media_id = request.invoiceId

            media_instance = await self.crud.get_invoice_media_by_id(media_id)
            # if media_instance.exportedToTally:
            #     raise HTTPException(status_code=400, detail="This Invoice is already Exported to Tally")
            
            data = await self.crud.get_invoice_json_details(media_id)
            if data is None:
                return JSONResponse(
                    status_code=status.HTTP_404_NOT_FOUND,
                    content={"message": message.INVOICE_MEDIA_NOT_FOUND}
                    )

            errors = validate_invoice_data(data)
            if errors:
                # Log warnings but don't block the export for validation errors
                for error in errors:
                    print(f"Validation Warning: {error}")
                # Only return error if it's a critical issue
                # return JSONResponse(status_code=400, content={"message": f"Field is missing: {errors[0]} where Invoice id={media_id}"})

            data = escape_special_characters_in_json(data)
            supplier_details = data["supplierDetails"]
            voucher_type = self.identify_transaction_type(data, request.companyName)
            steps={}
            i=1
            tax_details = data.get("taxDetails", {})
            if tax_details.get("cgstRate") is not None:
                steps[f"{i}"]=await  create_cgst_ledger(tax_details, request.companyName)
                i+=1
            if tax_details.get("sgstRate") is not None:
                steps[f"{i}"]=await create_sgst_ledger(tax_details, request.companyName)
                i+=1
            if tax_details.get("igstRate") is not None:
                steps[f"{i}"]=await create_igst_ledger(tax_details, request.companyName)
                i+=1
            # Shipping is now stored in taxDetails, not in charges
            if tax_details.get("shipping") is not None:
                steps[f"{i}"]=await create_shipping_ledger(data, request.companyName)
                i+=1
            for item in data.get("items", []):
                steps[f"{i}"]=await create_stockitem(item, request.companyName)
                i+=1
            steps[f"{i}"]=await create_ledger_purchase(supplier_details, request.companyName)
            i+=1
            steps[f"{i}"] = await create_voucher_purchase(data, request.companyName)

            # if result.get("status") in ["exception", "ignored"]:
            #     return JSONResponse(status_code=400, content={"message": "Invoice is not added in Tally"})

            # media_instance.exportedToTally = True
            # await media_instance.save()
            results[media_id]=steps

            return {"steps":results,"message": message.INVOICE_ADDED_TALLY}
        else:
            
            for media_id in request.invoiceIds:
                media_instance = await self.crud.get_invoice_media_by_id(media_id)
            # if media_instance.exportedToTally:
            #     raise HTTPException(status_code=400, detail="This Invoice is already Exported to Tally")

                
                data = await self.crud.get_invoice_json_details(media_id)
                if data is None:
                    return JSONResponse(
                        status_code=status.HTTP_404_NOT_FOUND,
                        content={"message": message.INVOICE_MEDIA_NOT_FOUND}
                        )

                errors = validate_invoice_data(data)
                if errors:
                    return JSONResponse(status_code=400, content={"message": f"Field is missing: {errors[0]} where Invoice id={media_id}"})

                data = escape_special_characters_in_json(data)
                supplier_details = data["supplierDetails"]
                voucher_type = self.identify_transaction_type(data, request.companyName)
                steps={}
                i=1
                tax_details = data.get("taxDetails", {})
                if tax_details.get("cgstRate") is not None:
                    steps[f"{i}"]=await  create_cgst_ledger(tax_details, request.companyName)
                    i+=1
                if tax_details.get("sgstRate") is not None:
                    steps[f"{i}"]=await create_sgst_ledger(tax_details, request.companyName)
                    i+=1
                if tax_details.get("igstRate") is not None:
                    steps[f"{i}"]=await create_igst_ledger(tax_details, request.companyName)
                    i+=1
                if data.get("charges", {}).get("shipping") is not None:
                    steps[f"{i}"]=await create_shipping_ledger(data, request.companyName)
                    i+=1
                for item in data.get("items", []):
                    steps[f"{i}"]=await create_stockitem(item, request.companyName)
                    i+=1
                steps[f"{i}"]=await create_ledger_purchase(supplier_details, request.companyName)
                i+=1
                steps[f"{i}"] = await create_voucher_purchase(data, request.companyName)

                # if result.get("status") in ["exception", "ignored"]:
                #     return JSONResponse(status_code=400, content={"message": "Invoice is not added in Tally"})

                # media_instance.exportedToTally = True
                # await media_instance.save()
                
                results[media_id]=steps

            return {"steps":results,"message": message.INVOICE_ADDED_TALLY}

    def identify_transaction_type(self,data: dict, company_name: str) -> str:
        if data.get("supplierDetails", {}).get("name") == company_name:
            return "purchase"
        elif data.get("buyerDetails", {}).get("name") == company_name:
            return "sale"
        return "unknown"




    async def get_files(self, companyName: str, username: str):
        user_session = UserCRUD(self.crud.session)
        user = await user_session.get_by_email(username)
        company_obj = await user_session.get_company_id(companyName, user.id)

        files = await self.crud.get_unprocessed_files(company_obj.id)

        grouped_files = defaultdict(list)

        for file in files:
            # Ensure file.date is a date object
            file_date = file.date if isinstance(file.date, date) else date.fromisoformat(file.date)
            grouped_files[file_date].append({
                "name": file.fileUrl,
                "createdAt":file.createdAt,
                "message":file.message
            })

        # Sort by actual date objects descending
        sorted_grouped = sorted(grouped_files.items(), key=lambda x: x[0], reverse=True)

        data = [
            {
                "date": date_key.isoformat(),  # Convert date object back to string here
                "files": file_list
            }
            for date_key, file_list in sorted_grouped
        ]

        return data
