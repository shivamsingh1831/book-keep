from pydantic import BaseModel
from typing import Optional, List,Any,Union
# class UploadStatement(BaseModel):
class BankInput(BaseModel):
    bank_name: str

