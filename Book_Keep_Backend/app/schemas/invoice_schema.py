from pydantic import BaseModel
from typing import Optional, List,Any,Union



# class InvoiceUpload(BaseModel):
    
#     files:List[dict(zip("file","fileType"))]
#     class config:
#         arbitrary_types_allowed = True
class InvoiceDelete(BaseModel):
    invoiceId: Optional[int] = None
    invoiceIds:Optional[List[int]]=None
class InvoiceApprovalRequest(BaseModel):
    invoiceId: int
    isApproved: bool
    data: dict[str, Any]

class UpdateFieldRequest(BaseModel):
    invoiceId: int
    category: str
    title: str
    value: Optional[Union[str,float]] = None
    itemId: Optional[int] = None
    companyName:str
    approvedForAll:bool
    invoice_sequence:Optional[int]=0
class TallySchema(BaseModel):
    invoiceId: Optional[int]=None
    invoiceIds:Optional[List[int]]=None
    companyName:str
class Listschema(BaseModel):
    status:Optional[int]=None
    search:Optional[str]=None
    sortkey:Optional[str]="createdAt"
    sortdirection:Optional[int]=1
    page:Optional[int]=1
    limit:Optional[int]=5
class delete(BaseModel):
    invoiceId:int