# --------------------------- standard / third-party imports ---------------------------
from typing import List, Optional

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    BackgroundTasks,
    Body,
    status,
)
from fastapi.responses import JSONResponse

# --------------------------- local imports ---------------------------
from app.services.invoice_service import InvoiceService
from app.dependencies import get_invoice_service, get_current_user
from app.schemas.invoice_schema import (
    InvoiceDelete,
    InvoiceApprovalRequest,
    UpdateFieldRequest,
    TallySchema,
    delete,
)
from app.utils.background_func import run_async_process_invoice


# --------------------------- Invoice router setup ---------------------------
router = APIRouter(
    prefix='/bookkeep',
    tags=['bookkeep'],
)


# --------------------------- Invoice Delete ---------------------------
@router.delete("/invoice/delete/")
async def delete_invoice(invoice_id:delete, service: InvoiceService = Depends(get_invoice_service)):
    return await service.delete_invoice(invoice_id)


# --------------------------- List Invoices ---------------------------
@router.get("/invoice/list/all/")
async def list_invoices(
    company: str,
    status: Optional[int] = 2,
    search: Optional[str] = None,
    sortKey: Optional[str] = "createdAt",
    sortDirection: Optional[int] = 1,
    page: Optional[int] = 1,
    limit: Optional[int] = 5,
   
    service: InvoiceService = Depends(get_invoice_service),
    username:str=Depends(get_current_user),
):
    # print("Sort API:", sortKey)
    return await service.list_invoices(company,username,status, search, sortKey, sortDirection, page, limit)


# --------------------------- Upload Invoice ---------------------------
@router.post("/invoice/upload/")
async def save_invoice(
    background_tasks:BackgroundTasks,
    company:str=Body(...),
   
    file: List[UploadFile] = File(...),
    
    service: InvoiceService = Depends(get_invoice_service),
    username:str=Depends(get_current_user),
    
    
):
    files=await service.save_invoice(company,username, file)
    for file in files:
        background_tasks.add_task(run_async_process_invoice,file,username)

    # for file_id in files:
    #     asyncio.create_task(run_async_process_invoice(file_id, username))
    
    return JSONResponse(status_code=status.HTTP_200_OK,content={"msg":"Data Saved"})


# --------------------------- Invoice data delete ---------------------------
@router.delete("/invoice/data/delete/")
async def delete_invoice_data(invoice_id: InvoiceDelete, service: InvoiceService = Depends(get_invoice_service)):
    return await service.delete_invoice_data(invoice_id)

# @router.post("/invoice/approve")
# async def approve_invoice(invoice_id: int, is_approved: bool, service: InvoiceService = Depends(get_invoice_service)):
#     return await service.approve_invoice(invoice_id, is_approved)

# @router.patch("/invoice/update")
# async def update_invoice_field(
#     invoice_id: int,
#     field: str,
#     value: str,
#     service: InvoiceService = Depends(get_invoice_service)
# ):
#     return await service.update_invoice_field(invoice_id, field, value)


# --------------------------- Export invoice to Tally ---------------------------
@router.post("/invoice/export/tally/")
async def export_to_tally(invoice_id: TallySchema, service: InvoiceService = Depends(get_invoice_service)):
    return await service.export_invoice_to_tally(invoice_id)


# --------------------------- Edit Invoice ---------------------------
@router.get("/invoice/data/edit/")
async def edit_invoice(
    invoiceId: int, 
    
    company: str,
    status: Optional[int] = 2,
    invoice_sequence:Optional[int]=0,

    search: Optional[str] = None,
    sortKey: Optional[str] = "createdAt",
    sortDirection: Optional[int] = 1,
    

    service: InvoiceService = Depends(get_invoice_service),
    username:str=Depends(get_current_user)
    ):
    # company: str,
    # status: Optional[int] = 2,
    # search: Optional[str] = None,
    # sortKey: Optional[str] = "createdAt",
    # sortDirection: Optional[int] = 1,
    return await service.edit_invoice(invoiceId,username,company,status,search,sortKey,sortDirection,invoice_sequence)
# username,company,status,search,sortKey,sortDirection


# --------------------------- Approve Invoice Details ---------------------------
@router.post("/invoice/details/submit/")
async def approve_invoice_details(payload: InvoiceApprovalRequest, service: InvoiceService = Depends(get_invoice_service)):
    return await service.approve_invoice(payload)


# --------------------------- Export invoice to JSON ---------------------------
@router.post("/invoice/export/json/")
async def export_to_json(invoice:InvoiceDelete, service: InvoiceService = Depends(get_invoice_service)):
    return await service.export_to_json(invoice)


# --------------------------- Update Invoice Field ---------------------------
@router.patch("/invoice/data/update/")
async def update_invoice_field(payload: UpdateFieldRequest, service: InvoiceService = Depends(get_invoice_service),username:str=Depends(get_current_user)):
    companyName=payload.companyName
    approvedForAll=payload.approvedForAll
    return await service.update_field(
        companyName,
        username,
        approvedForAll,
        invoice_id=payload.invoiceId,
        category=payload.category,
        title=payload.title,
        value=payload.value,
        item_id=payload.itemId,
        invoice_sequence=payload.invoice_sequence
    )


# --------------------------- Get Unprocessed invoices ---------------------------
@router.get('/invoice/Unprocessed/')
async def get_unprocessed_files(companyName:str,username:str=Depends(get_current_user),service: InvoiceService = Depends(get_invoice_service)):
    return await service.get_files(companyName,username)

