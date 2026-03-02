from pydantic import BaseModel, EmailStr
from app.messages import message
from typing import Optional
from typing import Optional,List
class UserCreate(BaseModel):
    name:str
    email: EmailStr
    password: str
class UserLogin(BaseModel):
   
    email: Optional[EmailStr]=None
    password: Optional[str]=None
    # remember_me_or_not:bool=False
    LoginType:Optional[bool]=0
    googleToken: Optional[str]=None

class UserRead(BaseModel):
    id: int
    email: EmailStr

    class Config:
        # orm_mode = True
        from_attributes = True

class TokenSchema(BaseModel):
    access_token: str
    refresh_token:str
    token_type: str = "bearer"
    message:str =message.LOGGED_IN
class EmailSchema(BaseModel):
    email:EmailStr
class RefreshToken(BaseModel):
    refresh_token:str
class AccessToken(BaseModel):
    access_token:str
class ResetLinkSchema(BaseModel):
    token:str
    password:str
class Userdata(BaseModel):
    email:EmailStr
    password:str
class CompanySchema(BaseModel):
    company:List[str]
class UserCompanieslist(BaseModel):
    companies:List[str]