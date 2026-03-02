# app/services/invoice_service.py
from fastapi import UploadFile, File
from app.crud.invoice import InvoiceCRUD
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from typing import List, Optional,Union,Callable,Awaitable
from app.core.config import settings
import os
from app.utils.gemini_model import gemini_text_mapping, gemini_pdf_text_mapping, gemini_bank_statement_mapping
from app.crud.invoice import InvoiceCRUD
from app.crud.bank import BankCrud
from datetime import datetime
import json
import asyncio
from asyncio import sleep, CancelledError, create_task
from app.constants import Status
import sys

from app.db.session import get_db,AsyncSessionLocal
from datetime import datetime
from fastapi import UploadFile, File, status
from fastapi.responses import JSONResponse
from typing import List
from pathlib import Path
from datetime import datetime
from app.utils.file_operations import delete_invoice_media
from app.utils.invoice_util import text_extraction,text_mapping,update_confidence_scores
import asyncio
from app.sockets.socket import emit_to_socket,emit_to_all
from fastapi.responses import JSONResponse
from app.messages import message
from app.constants import FILE_TYPES,Ocrtype
from app.utils.ollama_service import ollama_bank_statement_mapping
from app.utils.invoice_util import text_extraction

from app.utils.file_operations import delete_invoice_media
from Bank_utils import yes_bank, icici_bank, axis_bank, hdfc_bank, generic_bank


import logging
import traceback

# Create a specific s2s_logger for Redis connections
db_logger = logging.getLogger("db_logger")
db_logger.setLevel(logging.INFO)

# Create file handler
#db_handler = logging.FileHandler("back_logger.log")
db_handler = logging.StreamHandler()

db_handler.setLevel(logging.INFO)

# Create a formatter and add it to the handler
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
db_handler.setFormatter(formatter)

# Avoid duplicate handlers (important with gunicorn reloads)
if not any(isinstance(h, logging.StreamHandler) for h in db_logger.handlers):
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
    )
    handler.setFormatter(formatter)
    db_logger.addHandler(handler)

db_logger.propagate = False
db_logger.info("db_logger initialized (stdout)")

# Add file handler to db_logger (avoid duplicate file handlers)
# if not any(
#     isinstance(h, logging.FileHandler) and os.path.abspath(h.baseFilename) == os.path.abspath(db_handler.baseFilename)
#     for h in db_logger.handlers
# ):
#     db_logger.addHandler(db_handler)
#     log_path = os.path.abspath(db_handler.baseFilename)
#     db_logger.info("db_logger initialized (path=%s)", log_path)
#     print(f"db_logger initialized (path={log_path})")

async def process_invoice(invoice_id:int,username:str):
        
        async with AsyncSessionLocal() as db:
            crud=InvoiceCRUD(db)
            
            
        
            invoice =await crud.get_invoice_media_by_id(invoice_id)
            if not invoice:
                # raise HTTPException(
                #     status_code=status.HTTP_404_NOT_FOUND,
                #     detail=message.INVOICE_NOT_FOUND
                # )
                    # print('invoice is not there')
                    print('not invoice found')
                    await emit_to_socket(username,"0",invoice,Status.Error)
            if invoice.type !=FILE_TYPES.IMAGE and invoice.type!=FILE_TYPES.PDF:
                await crud.delete_invoice_media(invoice_id)
                # raise HTTPException(
                #     status_code=status.HTTP_406_NOT_ACCEPTABLE,
                #     detail=message.INVALID_FILE_FORMAT
                # )
                # return JSONResponse(
                #     status_code=status.HTTP_406_NOT_ACCEPTABLE,
                #     content={"message": message.INVALID_FILE_FORMAT}
                #     )
            # Simulate OCR and mapping logic
            # print('before ocr')
            db_logger.info("before ocr")  
            print('before ocr')  
            
            await emit_to_socket(username,"0",invoice,Status.Processing)
            try:
                if invoice.type==FILE_TYPES.IMAGE:
                    # print('image')
                    path=f'{settings.MEDIA_URL}{invoice.mediaUrl}'
                    print(path)
                    task=asyncio.create_task(emit_to_all(username,5,invoice,Status.Processing))
                    mapped_data_with_scores=await asyncio.to_thread(gemini_text_mapping,path)
                    task.cancel()
                    print(mapped_data_with_scores)
                else:
                    print('pdf')
                    path=f'{settings.MEDIA_URL}{invoice.fileUrl}'
                    task=asyncio.create_task(emit_to_all(username,5,invoice,Status.Processing))
                    mapped_data_with_scores=await asyncio.to_thread(gemini_pdf_text_mapping,path)
                    task.cancel()
                    
 

                print('done gemini work')
                print(mapped_data_with_scores['invoices'])
                for invoice_details in mapped_data_with_scores['invoices']:
                    if not invoice_details.get('isInvoice'):
                        print('not valid invoice')
                        if len(mapped_data_with_scores['invoices']) == 1:
                            await crud.add_unprocessed_file(invoice, message.INVOICE_INVALID)
                            await crud.delete_invoice_media(invoice_id)
                            await delete_invoice_media(invoice, invoice.type)
                            return await emit_to_socket(username, "0", invoice, Status.Error)
                        continue 
                     
                     
                    else:
                       
                        invoice_number = invoice_details["invoiceDetails"]["invoiceNo"]["value"]
                        supplier_name = invoice_details["supplierDetails"]["name"]["value"]
                        
                        if await crud.get_invoice_by_number_and_supplier(invoice,invoice_number,supplier_name)==True:
                            print('duplicate invoice')
                            print(invoice_number)
                            print(supplier_name)
                            
                        
                            if len(mapped_data_with_scores['invoices'])==1:
                                await crud.add_unprocessed_file(invoice,message.DUPLICATE_INVOICE)
                                await crud.delete_invoice_media(invoice_id)
                                await delete_invoice_media(invoice,invoice.type)
                                return  await emit_to_socket(username,"0",invoice,Status.duplicate,invoice_number)
                        else:
                            await crud.change_processing_status(invoice_id,96)
                            await emit_to_socket(username,"96",invoice,Status.Processing)
                            is_stored =await crud.store_data_from_json(invoice_details, invoice)
                            
                            # print('i am printing is_stored')
                            # print(is_stored)
                            
                            

                            # await emit_callback(sid,"85",invoice_id)
                            # await emit_callback(sid,"100",invoice_id)
                            await crud.change_processing_status(invoice_id, 98)
                            if is_stored:
                                await crud.approve_invoice(invoice_id,0,1)
                                await crud.change_processing_status(invoice_id, 100)
                                await emit_to_socket(username, "100", invoice,Status.Pending)
                            
                            
                            
                            else:
                                print('is_stored is not found')
                                await crud.approve_invoice(invoice_id,0,0)
                                await emit_to_socket(username, '0', invoice,Status.Error)
                                
                    
                    
                    
                

            
        
            except Exception as e:
                # Log full traceback to file for debugging
                tb = traceback.format_exc()
                db_logger.error(f"Exception processing invoice {invoice_id}: {tb}")
                print('exception', e)

                # Mark invoice as not stored and persist
                try:
                    await crud.approve_invoice(invoice_id, 0, 0)
                except Exception:
                    db_logger.exception("Failed to set invoice approval flag")

                invoice.is_stored = 0
                try:
                    db.add(invoice)
                    await db.commit()
                except Exception:
                    db_logger.exception("Failed to update invoice record after error")

                # Update processing status and record unprocessed file with brief error summary
                try:
                    await crud.change_processing_status(invoice_id, 0)
                except Exception:
                    db_logger.exception("Failed to change processing status")

                short_msg = f"{message.ERROR_OCR}: {str(e)[:200]}"
                try:
                    await crud.add_unprocessed_file(invoice, short_msg)
                except Exception:
                    db_logger.exception("Failed to record unprocessed file")

                # Notify client of error state (do not expose full traceback to clients)
                await emit_to_socket(username, "0", invoice, Status.Error)



async def run_async_process_invoice(file:int,username:str):
    try:
        await process_invoice(file, username)
    except Exception as e:
        print(f"[ERROR] Failed processing invoice {file}: {e}")


async def run_async_process_bank_statement(bank_statement_id: int, username: str):
    try:
        await process_bank_statement(bank_statement_id, username)
    except Exception as e:
        print(f"[ERROR] Failed processing bank statement {bank_statement_id}: {e}")

async def process_bank_statement(bank_statement_id: int, username: str):
    print(f"DEBUG: Starting process_bank_statement for id {bank_statement_id}")
    async with AsyncSessionLocal() as db:
        crud = BankCrud(db)
        
        bank_media = await crud.get_bank_statement_media_by_id(bank_statement_id)
        if not bank_media:
            print(f"Bank statement media {bank_statement_id} not found")
            return

        # Update status to Processing (e.g., 50)
        await crud.change_processing_status(bank_statement_id, 50)
        
        try:
            path = f"{settings.MEDIA_ROOT}/Bank_statement_folder/{bank_media.fileUrl}"
            print(f"Processing bank statement at: {path}")

            raw_choice = settings.BANK_STATEMENT_PARSER
            parser_choice = 3
            if isinstance(raw_choice, int):
                parser_choice = raw_choice
            elif isinstance(raw_choice, str):
                choice_str = raw_choice.strip().lower()
                if choice_str.isdigit():
                    parser_choice = int(choice_str)
                elif choice_str == "gemini":
                    parser_choice = 1
                elif choice_str == "regex":
                    parser_choice = 2
                elif choice_str == "ollama":
                    parser_choice = 3

            parser_name = {1: "gemini", 2: "regex", 3: "ollama"}.get(parser_choice, "ollama")
            db_logger.info(
                "Bank statement parser selected: %s (statement_id=%s, bank=%s, raw=%s)",
                parser_name,
                bank_statement_id,
                bank_media.bank_name,
                raw_choice,
            )

            if parser_choice == 1:
                print("DEBUG: Using Gemini API for bank statement mapping")
                db_logger.info("Bank statement parser: gemini (statement_id=%s)", bank_statement_id)
                result = await asyncio.to_thread(gemini_bank_statement_mapping, path)

            elif parser_choice == 2:
                print("DEBUG: Using regex-based parser for bank statement mapping")
                db_logger.info("Bank statement parser: regex (statement_id=%s)", bank_statement_id)
                bank_name = (bank_media.bank_name or "").lower()
                if "yes" in bank_name:
                    transactions = yes_bank.extract_yesbank_transactions(path)
                elif "icici" in bank_name:
                    transactions = icici_bank.extract_icici_transactions(path)
                elif "axis" in bank_name:
                    transactions = axis_bank.extract_axis_transactions(path)
                elif "hdfc" in bank_name:
                    transactions = hdfc_bank.extract_hdfc_transactions(path)
                else:
                    transactions = generic_bank.extract_transactions(path)

                result = {"transactions": transactions}
                db_logger.info(
                    "Regex parser extracted %s transactions (statement_id=%s)",
                    len(transactions),
                    bank_statement_id,
                )

            else:
                print("DEBUG: Using Local OCR + Ollama for bank statement mapping")
                db_logger.info("Bank statement parser: ollama (statement_id=%s)", bank_statement_id)
                # Step 1: Detect file type and extract text using local OCR
                file_ext = Path(path).suffix.lower()
                if file_ext == ".pdf":
                    file_type = FILE_TYPES.PDF
                elif file_ext in [".jpg", ".jpeg", ".png"]:
                    file_type = FILE_TYPES.IMAGE
                else:
                    file_type = FILE_TYPES.DOCUMENT

                if file_ext == ".csv":
                    with open(path, "r", encoding="utf-8") as f:
                        ocr_text = f.read()
                else:
                    rel_path = f"Bank_statement_folder/{bank_media.fileUrl}"
                    ocr_text, _ = await text_extraction(rel_path, file_type, db_logger)

                ocr_len = len(ocr_text or "")
                print(f"DEBUG: Extracted OCR text length: {ocr_len}")
                db_logger.info(
                    "OCR extracted text length %s (statement_id=%s)",
                    ocr_len,
                    bank_statement_id,
                )
                if ocr_text:
                    db_logger.info(
                        "OCR text sample (statement_id=%s): %s",
                        bank_statement_id,
                        (ocr_text[:2000]).replace("\n", " "),
                    )

                if not ocr_text:
                    print("Failed to extract text from bank statement")
                    await crud.approve_bank_statement(bank_statement_id, 0, 0)
                    return

                # Step 2: Call Local Ollama to extract transactions
                from app.utils.gemini_model import bank_statement_prompt
                result = await ollama_bank_statement_mapping(ocr_text, bank_statement_prompt)

            if not result or "transactions" not in result:
                print("Failed to extract transactions or empty result")
                await crud.approve_bank_statement(bank_statement_id, 0, 0)
                return

            transactions = result["transactions"]
            try:
                db_logger.info(
                    "Ollama parsed %s transactions (statement_id=%s). Sample: %s",
                    len(transactions),
                    bank_statement_id,
                    json.dumps(transactions[:5]),
                )
            except Exception:
                db_logger.info(
                    "Ollama parsed %s transactions (statement_id=%s).",
                    len(transactions),
                    bank_statement_id,
                )
            db_logger.info(
                "Parser returned %s transactions (statement_id=%s)",
                len(transactions),
                bank_statement_id,
            )
            if not transactions:
                print("No transactions found in the statement")
                await crud.approve_bank_statement(bank_statement_id, 0, 0)
                return

            # Store transactions
            is_stored = await crud.store_bank_transactions_from_json(transactions, bank_statement_id)
            
            if is_stored:
                await crud.approve_bank_statement(bank_statement_id, 1, 100)
                print(f"Successfully processed bank statement {bank_statement_id}")
            else:
                await crud.approve_bank_statement(bank_statement_id, 0, 0)
                print(f"Failed to store transactions for bank statement {bank_statement_id}")

        except Exception as e:
            print(f"DEBUG: Exception in process_bank_statement: {e}")
            tb = traceback.format_exc()
            db_logger.error(f"Exception processing bank statement {bank_statement_id}: {tb}")
            try:
                await crud.approve_bank_statement(bank_statement_id, 0, 0)
            except Exception as approve_e:
                print(f"DEBUG: Also failed to approve bank statement: {approve_e}")




# async def emit_and_update_status_safely(username: str, invoice_id: int, crud):
#     lock = get_invoice_lock(invoice_id)

#     async with lock:
#         try:
#             await emit_to_socket(username, "100", invoice_id, 0)
#             await crud.change_processing_status(invoice_id, 98)
#             await crud.change_processing_status(invoice_id, 100)
#         finally:
          
#             invoice_locks.pop(invoice_id, None)

         
