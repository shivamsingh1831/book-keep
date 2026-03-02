# --------------------------- standard / third-party imports ---------------------------
from typing import List

from fastapi import APIRouter, Depends, UploadFile, File, Body, BackgroundTasks
from fastapi.responses import JSONResponse
from app.utils.background_func import run_async_process_bank_statement

# --------------------------- local imports ---------------------------
from app.schemas import bank_schema
from app.services.bank_services import BankService
from app.dependencies import get_bank_service, get_current_user


# --------------------------- Router configuration ---------------------------
router = APIRouter(
    prefix='/bank-statements',
    tags=['bank statement'],
)


# --------------------------- Upload Bank Statement ---------------------------
@router.post('/statement/upload')
async def statment_upload(
    background_tasks: BackgroundTasks,
    bank_name: str = Body(...),
    file: List[UploadFile] = File(...),
    service: BankService = Depends(get_bank_service),
    username: str = Depends(get_current_user)
):
    statement_ids = await service.save_bank_statement(bank_name, username, file)
    for s_id in statement_ids:
        background_tasks.add_task(run_async_process_bank_statement, s_id, username)
    
    return JSONResponse(status_code=200, content={"msg": "Data Saved. Processing in background."})


# --------------------------- Add Bank ---------------------------
@router.post('/add-Bank')
async def add_bank(bank_name:bank_schema.BankInput,service:BankService=Depends(get_bank_service)):
    return await service.add_bank(bank_name.bank_name)


# --------------------------- Fetch All Banks ---------------------------
@router.get('/fetch-all-banks/')
async def get_banks(service:BankService=Depends(get_bank_service)):
    return await service.fetch_bank()


# --------------------------- Match Bank Transactions ---------------------------
@router.post('/match-transaction/')
async def match(statement_id:int,service:BankService=Depends(get_bank_service)):
    return await service.match_invoice_transactions(statement_id)


# --------------------------- List Bank Statements ---------------------------
@router.get('/list')
async def bank_statement_list(page:int,limit:int,service:BankService=Depends(get_bank_service),username:str=Depends(get_current_user)):
    skip = (page - 1) * limit
    return await service.get_user_bank_statements_paginated(username,skip,limit)