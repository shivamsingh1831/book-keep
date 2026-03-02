from sqlalchemy import Column, String, Float, Boolean, Integer, ForeignKey, DateTime,DECIMAL,Date
from sqlalchemy.orm import relationship, Mapped, mapped_column

from app.db.base import Base
import datetime
from app.models.user import User,UserCompanies
import uuid
from datetime import date
from .invoices import InvoiceMedia
from .user import User
class BankStatementMedia(Base):
    __tablename__ = "bank_statement_media"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    file_type:Mapped[str]=mapped_column(String(255), nullable=False)
    fileUrl: Mapped[str] = mapped_column(String(255), nullable=True)
    bank_name:Mapped[str]=mapped_column(String(255),nullable=False)
    createdAt: Mapped[datetime.datetime] = mapped_column(default=datetime.datetime.utcnow)
    status: Mapped[int] = mapped_column(default=0)
    is_stored: Mapped[int] = mapped_column(Integer, default=2)
    user=mapped_column(ForeignKey('users.id',ondelete="CASCADE"))
class BankStatement(Base):
    __tablename__ = "bank_statement"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    bankstatement_id=mapped_column(ForeignKey('bank_statement_media.id',ondelete="CASCADE"))
    date:Mapped[str]=mapped_column(String(255),nullable=False)
    description:Mapped[str | None]=mapped_column(String(255),nullable=True)
    chq_ref_no:Mapped[str | None]=mapped_column(String(255),nullable=True)
    credit:Mapped[float | None] = mapped_column(DECIMAL(20, 2), nullable=True)
    debit:Mapped[float | None] = mapped_column(DECIMAL(20, 2), nullable=True)
    balance:Mapped[float | None] = mapped_column(DECIMAL(20, 2), nullable=True)
    
    
class SupportedBanks(Base):
    __tablename__ = "supported_banks"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    bankName:Mapped[str]=mapped_column(String(255),nullable=False)


class MatchedInvoices(Base):
    __tablename__="matched_banks"
    id:Mapped[int] = mapped_column(primary_key=True, index=True)
    bank_transaction_id=mapped_column(ForeignKey('bank_statement.id',ondelete="CASCADE"),nullable=True)
    matchedInvoice_id=mapped_column(ForeignKey('invoiceMedia.id',ondelete="CASCADE"),nullable=True)


