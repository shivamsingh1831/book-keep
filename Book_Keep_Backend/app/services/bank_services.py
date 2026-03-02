from app.crud.bank import BankCrud
from typing import List
from fastapi import UploadFile,File
from pathlib import Path
from app.core.config import settings
from datetime import datetime
import json
from app.services.user_service import UserCRUD
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.Bank import BankStatementMedia
import os 
from sqlalchemy import select
from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from app.messages import message
from Bank_utils import yes_bank, icici_bank, axis_bank, hdfc_bank, generic_bank
from app.models.Bank import BankStatement
from app.crud.user import UserCRUD
from app.utils import matched_util
from fuzzywuzzy import fuzz
from datetime import datetime
from typing import List, Dict, Optional, Tuple
class BankService:
    def __init__(self,crud:BankCrud):
        self.crud=crud
    async def save_bank_statement(self,bank_name:str,username:str,files: List[UploadFile] = File(...)):
        bank_statement_ids = []
        for file in files:
            ext = Path(file.filename).suffix.lower()
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            filename_parts = file.filename.split(".")
            inner_ext = ext.removeprefix(".")
            if not inner_ext:
                inner_ext = "bin"
            new_filename = f"{filename_parts[0]}_{timestamp}.{inner_ext}"
            file_path = os.path.join(f'{settings.MEDIA_ROOT}/Bank_statement_folder', new_filename)
            session=self.crud.session
            user_session=UserCRUD(session)
            user=await user_session.get_by_email(username)
            user_id=user.id

            try:
                with open(file_path, "wb") as f:
                    content = await file.read()
                    f.write(content)
                file_type = inner_ext or "document"
                bank_obj=await self.crud.create_bankstatement_media(file_type,bank_name,new_filename,user_id)
                if bank_obj:
                    bank_statement_ids.append(bank_obj.id)
                
            except Exception as e:
                print(f"Error saving bank statement file: {e}")
        
        return bank_statement_ids
            
    async def add_bank(self,bank_name:str):
        bank_obj=await self.crud.add_bank(bank_name)
        if bank_obj is None:
            return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST,content={'msg':message.Error_Saving_bank})
        else:
            return JSONResponse(status_code=status.HTTP_200_OK,content={'msg':message.Bank_Added_Sucessfully})
    async def fetch_bank(self):
        result=await self.crud.fetch_all_bank()
        # result1=await self.crud.get_invoices_60_days_before('25/06/2022')
        # for r in result1:
        #     print(r)
        return [{"id": bank.id, "bankName": bank.bankName} for bank in result]
    # async def match_bank(self,transaction):
    #     invoices_data=self.crud.get_invoices_60_days_before(transaction['date'])


# Helper 1: Top-N closest invoices by amount
    async def get_top_n_closest_by_amount(self,transaction_amount: float, invoices: List[Dict], top_n: int = 5) -> List[Dict]:
        sorted_invoices = sorted(
            invoices,
            key=lambda inv: abs(inv['total_amount'] - transaction_amount)
        )
        return sorted_invoices[:top_n]


# Helper 2: Filter invoices close in date (e.g., within 5 days)
    async def filter_by_date(self,txn_date: datetime, invoices: List[Dict], date_diff_days: int = 5) -> List[Dict]:
        return [
            inv for inv in invoices
            if abs((txn_date - datetime.strptime(inv['invoice_date'], "%d/%m/%Y")).days) <= date_diff_days
        ]


# Helper 3: Best fuzzy match using supplier name
    async def best_fuzzy_match(self,narration: str, invoices: List[Dict], min_score: int = 70) -> Tuple[Optional[Dict], int]:
        narration = narration.lower()
        best_score = 0
        best_invoice = None

        for inv in invoices:
            score = fuzz.partial_ratio(inv['supplier_name'].lower(), narration)
            if score > best_score:
                best_score = score
                best_invoice = inv

        if best_score >= min_score:
            return best_invoice, best_score
        return None, 0


# MAIN async matcher
    async def match_transaction(self,transaction: Dict, invoices: List[Dict]):
        txn_amount = transaction['amount']
        txn_date = transaction['date']  # must be a datetime object
        narration = transaction['narration']

        top_invoices = await self.get_top_n_closest_by_amount(txn_amount, invoices, top_n=4)
        date_filtered = await self.filter_by_date(txn_date, top_invoices, date_diff_days=5)

        if not date_filtered:
            return None, "No close date match"

        best_match, score = await self.best_fuzzy_match(narration, date_filtered)

        if best_match:
            return best_match
        return None
    async def match_invoice_transactions(self,statement_id):
        transactions=await self.crud.get_by_statement_id(statement_id)
        
        for txn in transactions:
            invoices=await self.crud.get_invoices_60_days_before(txn.date)
            result=await self.match_transaction(txn,invoices)
            if result is not None:
                matched=await self.crud.add_matched_invoices(txn.id,result.id)
  # adjust import to your project

    async def get_user_bank_statements_paginated(
        self,
        username: str,
        skip: int = 0,
        limit: int = 10
    ):
        try:
            session=UserCRUD(self.crud.session)
            user_id=await session.get_by_email(username)
            print(user_id.id)
            stmt = (
                select(
                    BankStatementMedia.id,
                    BankStatementMedia.bank_name,
                    BankStatementMedia.createdAt
                )
                .where(BankStatementMedia.user == user_id.id)
                .order_by(BankStatementMedia.createdAt.desc())
                .offset(skip)
                .limit(limit)
            )

            result = await self.crud.session.execute(stmt)
            data = [
                    {
                        "id": row.id,
                        "bank_name": row.bank_name,
                        "created_at": row.createdAt.strftime("%d/%m/%Y %H:%M:%S")
                    }
                    for row in result.fetchall()
                ]

            return JSONResponse(
                    content={"success": True, "data": data},
                    status_code=status.HTTP_200_OK
                )

        except Exception as e:
            return JSONResponse(
                content={"success": False, "message": str(e)},
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
