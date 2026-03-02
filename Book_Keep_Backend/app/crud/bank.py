from typing import List, Dict
from sqlalchemy.future import select
from app.models.Bank import BankStatementMedia,SupportedBanks,BankStatement,MatchedInvoices
from sqlalchemy import func,delete,literal,cast,BINARY
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User,UserCompanies,SessionId
from app.schemas.user import UserCreate,UserCompanieslist
from sqlalchemy import select
from datetime import datetime, timedelta
from app.models.invoices import Invoice, FieldDetail, FieldIntegerDetail, SupplierDetail, ChargeDetail
from sqlalchemy.orm import aliased
from datetime import datetime, timedelta
class BankCrud:
    def __init__(self,session: AsyncSession):
        self.session=session
    async def create_bankstatement_media(self,file_type:str,bank_type:str,file_name:str,user_id:int):
        try:
            print(user_id)
            bank_obj=BankStatementMedia(file_type=file_type,fileUrl=file_name,bank_name=bank_type,user=user_id)
            self.session.add(bank_obj)
            
            await self.session.commit()
            await self.session.refresh(bank_obj)
            return bank_obj
        except Exception as e:
            print(e)
            return None

    async def add_bank(self,bank_name):
        try:
            bank_obj=SupportedBanks(bankName=bank_name)
            self.session.add(bank_obj)
            
            await self.session.commit()
            await self.session.refresh(bank_obj)
            return bank_obj
        except Exception as e:
            print(e)
            return None
    async def fetch_all_bank(self):
        result = await self.session.execute(select(SupportedBanks))
        return result.scalars().all()




    async def get_invoices_60_days_before(self, target_date: str):
        # Define aliases for the FieldDetail and FieldIntegerDetail tables
        supplier_name = aliased(FieldDetail)
        invoice_number = aliased(FieldDetail)
        invoice_date = aliased(FieldDetail)
        total_amount = aliased(FieldIntegerDetail)

        # Parse date string to datetime
        new_date = datetime.strptime(target_date, "%Y%m%d")
        target_dt = new_date.strftime("%d/%m/%Y")
        print(target_dt)
        start_dt = target_dt - timedelta(days=60)

        # Query all relevant invoices
        stmt = (
            select(
                supplier_name.value.label("supplier_name"),
                invoice_number.value.label("invoice_number"),
                invoice_date.value.label("invoice_date"),
                total_amount.value.label("total_amount"),
            )
            .select_from(Invoice)
            .join(supplier := SupplierDetail, Invoice.supplierDetails_id == supplier.id)
            .join(supplier_name, supplier.name_id == supplier_name.id)
            .join(invoice_number, Invoice.invoiceNo_id == invoice_number.id)
            .join(invoice_date, Invoice.date_id == invoice_date.id)
            .join(charge := ChargeDetail, Invoice.charges_id == charge.id)
            .join(total_amount, charge.total_id == total_amount.id)
        )

        result = await self.session.execute(stmt)
        rows = result.fetchall()

        # Filter by date range using Python datetime
        filtered = []
        for row in rows:
            try:
                inv_date = datetime.strptime(row.invoice_date, "%d/%m/%Y")
                if start_dt <= inv_date <= target_dt:
                    filtered.append({
                        "supplier_name": row.supplier_name,
                        "invoice_number": row.invoice_number,
                        "invoice_date": row.invoice_date,
                        "total_amount": float(row.total_amount)
                    })
            except Exception as e:
                continue

        return filtered

    async def get_by_statement_id(self,statement_id:int):
        print(statement_id)
        stmt=await self.session.execute(select(BankStatement).where(BankStatement.bankstatement_id==statement_id))
        result=stmt.scalars().all()
        return result
    async def add_matched_invoices(self,bank_statement_id:int,invoice_id:int):
        match_obj=MatchedInvoices(bank_transaction_id=bank_statement_id)
        self.session.add(match_obj)
        await self.session.commit()

    async def get_bank_statement_media_by_id(self, statement_id: int):
        stmt = await self.session.execute(select(BankStatementMedia).where(BankStatementMedia.id == statement_id))
        return stmt.scalar_one_or_none()

    async def change_processing_status(self, bank_statement_id: int, status_val: int):
        stmt = select(BankStatementMedia).where(BankStatementMedia.id == bank_statement_id)
        result = await self.session.execute(stmt)
        bank_obj = result.scalar_one_or_none()
        if bank_obj:
            bank_obj.status = status_val
            await self.session.commit()

    async def store_bank_transactions_from_json(self, transactions: List[Dict], bank_statement_id: int):
        try:
            for txn in transactions:
                # Handle potential key variations from LLM output
                date_val = txn.get("date")
                desc_val = txn.get("description") or txn.get("narration")
                chq_ref_val = (
                    txn.get("chq_ref_no")
                    or txn.get("chq_ref")
                    or txn.get("reference_no")
                    or txn.get("reference_number")
                    or txn.get("cheque_no")
                    or txn.get("cheque_number")
                )
                debit_val = txn.get("debit")
                credit_val = txn.get("credit")
                balance_val = txn.get("balance")

                txn_obj = BankStatement(
                    bankstatement_id=bank_statement_id,
                    date=str(date_val),
                    description=desc_val,
                    chq_ref_no=chq_ref_val,
                    debit=debit_val,
                    credit=credit_val,
                    balance=balance_val
                )
                self.session.add(txn_obj)
            
            await self.session.commit()
            return True
        except Exception as e:
            print(f"DEBUG: Error storing bank transactions: {e}")
            await self.session.rollback()
            return False

    async def approve_bank_statement(self, bank_statement_id: int, is_stored: int, status_val: int):
        stmt = select(BankStatementMedia).where(BankStatementMedia.id == bank_statement_id)
        result = await self.session.execute(stmt)
        bank_obj = result.scalar_one_or_none()
        if bank_obj:
            bank_obj.is_stored = is_stored
            bank_obj.status = status_val
            await self.session.commit()
        
