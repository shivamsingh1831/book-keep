from fastapi import Depends,status,HTTPException
from typing import Annotated
from jose import jwt,JWTError,ExpiredSignatureError
# import jwt
# from app.models.user import 

from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.crud.user import UserCRUD
from app.crud.invoice import InvoiceCRUD
from app.crud.bank import BankCrud
from app.services.user_service import UserService
from app.services.invoice_service import InvoiceService
from app.services.bank_services import BankService
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from app.core.config import settings
async def get_user_service(db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(UserCRUD(db))

async def get_invoice_service(db: AsyncSession = Depends(get_db)) -> InvoiceService:
    
    return InvoiceService(InvoiceCRUD(db))
async def get_bank_service(db: AsyncSession = Depends(get_db))->BankService:
    return BankService(BankCrud(db))

# async def get_current_user(db: AsyncSession = Depends(get_db)) -> InvoiceService:
#     return InvoiceService(InvoiceCRUD(db))
oauth2_scheme=OAuth2PasswordBearer(tokenUrl='account/auth/login')
async def get_current_user(token: str = Depends(oauth2_scheme)):

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=settings.ALGORITHM)
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
       
    except ExpiredSignatureError:
        raise credentials_exception
   
   
    return username