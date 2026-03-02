from sqlalchemy import Column, String, Float, Boolean, Integer, ForeignKey, DateTime,DECIMAL,Date
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import date

from app.db.base import Base
import datetime
from app.models.user import User,UserCompanies
import uuid

class FieldDetail(Base):
    __tablename__ = "field_details"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    value: Mapped[str] = mapped_column(String(1000), nullable=True)
    confidenceScore: Mapped[float] = mapped_column(default=0.0)
    approved: Mapped[bool] = mapped_column(default=False)
    invoicemedia_id=mapped_column(ForeignKey("invoiceMedia.id", ondelete="CASCADE"),nullable=False)
    
class FieldIntegerDetail(Base):
    __tablename__ = "field_integer_details"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    value: Mapped[float | None] = mapped_column(DECIMAL(20, 2), nullable=True)
    confidenceScore: Mapped[float] = mapped_column(Float, default=0.0)
    approved: Mapped[bool] = mapped_column(Boolean, default=False)
    invoicemedia_id=mapped_column(ForeignKey("invoiceMedia.id", ondelete="CASCADE"),nullable=False)


class SupplierDetail(Base):
    __tablename__ = "invoice_supplier_details"
    id: Mapped[int] = mapped_column(primary_key=True)
    name_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    address_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    contact_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    gstin_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    stateName_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    code_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    email_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    companyPan_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    invoices = relationship("Invoice", back_populates="supplier_details", cascade="all, delete-orphan", passive_deletes=True)
    vatNo_id= mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))


class BuyerDetail(Base):
    __tablename__ = "invoice_buyer_details"
    id: Mapped[int] = mapped_column(primary_key=True)
    name_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    address_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    gstin_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    stateName_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    code_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    invoice = relationship("Invoice", back_populates="buyer_details", cascade="all, delete-orphan", passive_deletes=True)
    vatNo_id= mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))

class ConsigneeDetail(Base):
    __tablename__ = "invoice_consignee"
    id: Mapped[int] = mapped_column(primary_key=True)
    name_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    address_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    gstin_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    stateName_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    code_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    invoice = relationship("Invoice", back_populates="consignee_details", cascade="all, delete-orphan", passive_deletes=True)
    vatNo_id= mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))

class ChargeDetail(Base):
    __tablename__ = "invoice_charges"
    id: Mapped[int] = mapped_column(primary_key=True)
    subtotal_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    discountRate_id=mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"), nullable=True)
    discount_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"), nullable=True)
    
    total_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    currency_id=mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    baseCurrency_id=mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    conversionrate_id=mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
   
    invoice = relationship("Invoice", back_populates="charge_details", cascade="all, delete-orphan", passive_deletes=True)
    


class TaxDetail(Base):
    __tablename__ = "invoice_tax_details"
    id: Mapped[int] = mapped_column(primary_key=True)
    taxableValue_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    cgstRate_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"), nullable=True)
    cgstAmount_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"), nullable=True)
    sgstRate_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"), nullable=True)
    sgstAmount_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"), nullable=True)
    igstRate_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"), nullable=True)
    igstAmount_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"), nullable=True)
    totalTaxAmount_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    vatRate_id= mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    vatAmount_id= mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    taxAmountInWords_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    roundoff_id=mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    additionalChargesPercentage_id=mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    additionalCharges_id=mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    serviceChargesPercentage_id=mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    serviceCharges_id=mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    shipping_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    exciseRate_id=mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    exciseCharges_id=mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    # vatRate_id=mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    # vatAmount_id=mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))

    invoice = relationship("Invoice", back_populates="tax_details", cascade="all, delete-orphan", passive_deletes=True)


class CompanyBankDetail(Base):
    __tablename__ = "companyBankDetails"
    id: Mapped[int] = mapped_column(primary_key=True)
    accountHolderName_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    bankName_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    accountNo_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    branchIfsc_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    swiftCode_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    invoice = relationship("Invoice", back_populates="company_bank_details", cascade="all, delete-orphan", passive_deletes=True)


class InvoiceMedia(Base):
    __tablename__ = "invoiceMedia"
    id: Mapped[int] = mapped_column(primary_key=True)
    mediaUrl: Mapped[str] = mapped_column(String(255), nullable=True)
    fileUrl: Mapped[str] = mapped_column(String(255), nullable=True)
    createdAt: Mapped[datetime.datetime] = mapped_column(default=datetime.datetime.utcnow)
    approved: Mapped[bool] = mapped_column(default=False)
    type: Mapped[str] = mapped_column(String(255), nullable=True)
    invoice: Mapped["Invoice"] = relationship("Invoice", back_populates="invoice_media")
    is_stored: Mapped[int] = mapped_column(Integer, default=2)
    status: Mapped[int] = mapped_column(default=0) 
    user=mapped_column(ForeignKey("users.id",ondelete="CASCADE"))
    user_company=mapped_column(ForeignKey("usercompanies.id",ondelete="CASCADE"))
   




class Invoice(Base):
    __tablename__ = "invoice"

    id: Mapped[int] = mapped_column(primary_key=True)
    invoiceMedia_id = mapped_column(ForeignKey("invoiceMedia.id", ondelete="CASCADE"))

    invoiceNo_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    ewayBillNo_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    date_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    ackNo_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    ackDate_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    modeOfPayment_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"), nullable=True)

    supplierDetails_id = mapped_column(ForeignKey("invoice_supplier_details.id", ondelete="CASCADE"))
    buyerDetails_id = mapped_column(ForeignKey("invoice_buyer_details.id", ondelete="CASCADE"))
    consigneeDetails_id = mapped_column(ForeignKey("invoice_consignee.id", ondelete="CASCADE"))
    companyBankDetails_id = mapped_column(ForeignKey("companyBankDetails.id", ondelete="CASCADE"))
    charges_id = mapped_column(ForeignKey("invoice_charges.id", ondelete="CASCADE"))
    taxDetails_id = mapped_column(ForeignKey("invoice_tax_details.id", ondelete="CASCADE"))

    item_details = relationship("ItemDetail", back_populates="invoice", cascade="all, delete-orphan", passive_deletes=True)
    supplier_details = relationship("SupplierDetail", back_populates="invoices")
    buyer_details = relationship("BuyerDetail", back_populates="invoice")
    consignee_details = relationship("ConsigneeDetail", back_populates="invoice")
    company_bank_details = relationship("CompanyBankDetail", back_populates="invoice")
    charge_details = relationship("ChargeDetail", back_populates="invoice")
    tax_details = relationship("TaxDetail", back_populates="invoice")
    invoice_media = relationship("InvoiceMedia", cascade="all, delete-orphan", passive_deletes=True,single_parent=True,)


class ItemDetail(Base):
    __tablename__ = "invoice_item_details"
    id: Mapped[int] = mapped_column(primary_key=True)
    invoice_id = mapped_column(ForeignKey("invoice.id", ondelete="CASCADE"))
    description_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    hsnCode_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    quantity_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    unit_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    rate_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    discountPerecentage_id=mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"))
    discount_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"), nullable=True)
    amount_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    cgstRate_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"), nullable=True)
    cgstAmount_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"), nullable=True)
    sgstRate_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"), nullable=True)
    sgstAmount_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"), nullable=True)
    igstRate_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"), nullable=True)
    igstAmount_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"), nullable=True)
    vatRate_id = mapped_column(ForeignKey("field_details.id", ondelete="CASCADE"), nullable=True)
    vatAmount_id = mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"), nullable=True)
    
    invoice = relationship("Invoice", back_populates="item_details")
class DeletedFile(Base):
    __tablename__="deleted_files"
    id: Mapped[int] = mapped_column(primary_key=True)
    fileUrl: Mapped[str] = mapped_column(String(255), nullable=True)
    user_company=mapped_column(ForeignKey("usercompanies.id",ondelete="CASCADE"))
    date: Mapped[Date] = mapped_column(Date, default=date.today)
    createdAt: Mapped[datetime.datetime] = mapped_column(default=datetime.datetime.utcnow)
    message: Mapped[str] = mapped_column(String(255), nullable=True)

class CurrencyDetail(Base):
    __tablename__="currency_details"
    id: Mapped[int] = mapped_column(primary_key=True)
    details_id=mapped_column(ForeignKey("field_integer_details.id", ondelete="CASCADE"))
    currency=mapped_column(String(3),nullable=True,default='INR')
    confidenceScore: Mapped[float] = mapped_column(default=0.0)
    approved: Mapped[bool] = mapped_column(default=False)



