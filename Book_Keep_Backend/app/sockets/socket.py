from app.socketio_server import sio
from app.dependencies import get_invoice_service
from app.crud.invoice import InvoiceCRUD,UserCRUD
from app.models.invoices import InvoiceMedia
from app.db.session import AsyncSessionLocal
import asyncio
from sqlalchemy.orm import joinedload
from app.services.invoice_service import InvoiceService
from urllib.parse import parse_qs
from sqlalchemy import select
from socketio.exceptions import ConnectionRefusedError
from app.models.invoices import InvoiceMedia,FieldDetail,FieldIntegerDetail,Invoice,SupplierDetail,ChargeDetail
from app.utils.security import verify_jwt
from asyncio import sleep
from app.constants import Status
from datetime import datetime
from enum import Enum
from app.utils.file_operations import clean_filename
from app.constants import FILE_TYPES
from typing import Optional
# from app.utils.
so = sio
connected_user={}



@so.event
async def connect(sid,env):
    try:
        # await so.emit('in_connect', {"id": sid}, to= sid)
        # import time
        # time.sleep(5)
        print('user connected',sid)
        query_string = env.get('QUERY_STRING')
        query_params = parse_qs(query_string)
        token = query_params.get('authorization', None)
        # print(token)
        if not token:
            print('token is not Provided')
            raise ConnectionRefusedError('Token is not Provided')
        token=token[0]
        # print(token)
        result=verify_jwt(token)
        # print(result)
        
        if result is None:
            raise ConnectionRefusedError('Token is Invalid')
        else:
            async with AsyncSessionLocal() as session:
                crud = UserCRUD(session)
                user=await crud.get_by_email(result)

                user_data=await crud.save_sid(sid,user.id)
                await so.emit('connected',{"msg":"connected"},to=sid)
               
    except Exception as e:
        print(e)
        raise ConnectionRefusedError("Authentication service unavailable")

@so.event
async def disconnect(sid):
    async with AsyncSessionLocal() as session:
                crud = UserCRUD(session)
                await crud.delete_by_sid(sid)
    print("user disconnected",sid)
# @so.event()
# async def start_processing(sid,data):
#     async with AsyncSessionLocal as session:
#         crud = UserCRUD(session)
#         user_sid=await crud.get_sid(username) 

async def emit_to_socket(username: str, percentage: str, invoice_media: InvoiceMedia,value:int,invoiceNumber: Optional[str] = None):
    print('in emit')
    entry={}
    
    async with AsyncSessionLocal() as session:
            # print("hiiii")
            # print(username)

            crud = UserCRUD(session)
            user=await crud.get_by_email(username)
            user_sid=await crud.get_sid(user.id)
            # print(user.id)
            if (isinstance(value, Enum) and value.value == 3) or value == 3:

                if invoice_media.type==FILE_TYPES.IMAGE:
                    file_name=clean_filename(invoice_media.mediaUrl)
                else:
                    file_name=clean_filename(invoice_media.fileUrl)

                entry={
                    "fileName":file_name,
                    "id":invoice_media.id,
                    "percentage":0,
                    "status":3,
                    "msg":"Error while Processing"
                }
            elif (isinstance(value, Enum) and value.value == 4) or value == 4:
                if invoice_media.type==FILE_TYPES.IMAGE:
                    file_name=clean_filename(invoice_media.mediaUrl)
                else:
                    file_name=clean_filename(invoice_media.fileUrl)

                entry={
                    "fileName":file_name,
                    "id":invoice_media.id,
                    "invoiceNo":invoiceNumber,
                    "percentage":0,
                    "status":4,
                    "msg":"Error while Processing"
                }
            
            else:
                
                    # result = await session.execute(
                    #     select(InvoiceMedia)
                    #     .where(InvoiceMedia.user ==user.id)
                    #     .where(InvoiceMedia.status < 100)
                    #     .where(InvoiceMedia.is_stored == 2)
                    # )
                    # files = result.scalars().all()
                    # print(len(files))

                    # pending_files = [
                    #     {"file_id": file.id, "status": file.status}
                    #     for file in files
                    # ]
                    
                if user_sid is None:
                    print('user is not there')
                    return 
                else:
                
                    if invoice_media.status<100:
                        
                        entry = {

                            "id": invoice_media.id,
                            "percentage": percentage,
                            "status":value.value if isinstance(value, Enum) else int(value)
                        }
                    
                    # If this is the invoice that reached 100%, add extra details
                    
                        
                    elif invoice_media.status==100:
                        print("i am in file_status")
                        invoice_result = await session.execute(
                            select(Invoice)
                            .options(
                                joinedload(Invoice.supplier_details),
                                joinedload(Invoice.charge_details),
                                joinedload(Invoice.invoice_media)
                            )
                            .where(Invoice.invoiceMedia_id == invoice_media.id).limit(1)
                        )
                        invoice = invoice_result.scalar_one_or_none()

                        if invoice:
                            supplier_name = await session.get(FieldDetail, invoice.supplier_details.name_id)
                            invoice_no = await session.get(FieldDetail, invoice.invoiceNo_id)
                            invoice_date = await session.get(FieldDetail, invoice.date_id)
                            total_amount = None
                            if invoice.charge_details:
                                total_amount = await session.get(FieldIntegerDetail, invoice.charge_details.total_id)

                            entry.update({
                                    "id": invoice_media.id,
                                "vendor": supplier_name.value if supplier_name else None,
                                "invoiceNo": invoice_no.value if invoice_no else None,
                                "date":invoice_date.value if invoice_date else None,
                                "createdAt": invoice_media.createdAt.isoformat(),
                                "amount": float(total_amount.value) if total_amount and total_amount.value else None,
                                "percentage": 100,   # override with passed percentage
                                "status": 0            # override with passed value if needed
                            })
            for user in user_sid:
                # print(user)
                # print("sending ",percentage,end=" ")
                # print("for",user)
                await so.emit("status_update",[entry]
                , to=user.sid)
            
            
                        

              

async def emit_to_all(username: str, percentage: int,invoice:InvoiceMedia,value:int):
    # print(percentage)
    async with AsyncSessionLocal() as session:
        crud=InvoiceCRUD(session)
        try:
            # print('hi')
            while percentage < 90:
                # print('i am in percentage')
                await sleep(0.5)
                percentage += 5
                await crud.change_processing_status(invoice.id,percentage)
                await emit_to_socket(username, percentage, invoice, value)
                
                
        except asyncio.CancelledError:
            print("emit_to_all task was cancelled")
            return








# from urllib.parse import parse_qs

# from app.crud.user import UserCRUD
# from app.utils.security import verify_jwt

# @so.event
# async def connect(sid, env):
#     try:
#         print(f'🔌 [CONNECT] Incoming SID: {sid}')
#         query_string = env.get('QUERY_STRING', '')
#         query_params = parse_qs(query_string)
#         token = query_params.get('authorization', [None])[0]

#         if not token:
#             print(f'❌ No token provided in connection from SID: {sid}')
#             raise ConnectionRefusedError('Token not provided')

#         print(f'🔑 Token received: {token[:20]}...')

#         result = verify_jwt(token)
#         if result is None:
#             print(f'❌ Invalid token for SID: {sid}')
#             raise ConnectionRefusedError('Invalid token')

#         async with AsyncSessionLocal() as session:
#             crud = UserCRUD(session)
#             user = await crud.get_by_email(result)
#             if not user:
#                 print(f'❌ No user found for decoded token: {result}')
#                 raise ConnectionRefusedError('User not found')

#             await crud.save_sid(sid, user.id)

#         await sio.emit("connect", {"msg": "connected"}, to=sid)
#         print(f'✅ User {user.email} connected with SID: {sid}')

#     except Exception as e:
#         print(f'🔥 [CONNECT ERROR] SID: {sid} - {str(e)}')
#         raise ConnectionRefusedError('Authentication failed')


# @so.event
# async def disconnect(sid):
#     try:
#         async with AsyncSessionLocal() as session:
#             crud = UserCRUD(session)
#             await crud.delete_by_sid(sid)
#         print(f'🔌 [DISCONNECT] SID: {sid} disconnected')
#     except Exception as e:
#         print(f'🔥 [DISCONNECT ERROR] SID: {sid} - {str(e)}')


# async def emit_to_socket(username: str, percentage: str, invoice_id: int, status: str):
#     async with AsyncSessionLocal() as session:
#         crud = UserCRUD(session)
#         user = await crud.get_by_email(username)
#         if not user:
#             print(f'❌ emit_to_socket: No user found for {username}')
#             return

#         user_sid = await crud.get_sid(user.id)
#         if not user_sid:
#             print(f'❌ emit_to_socket: No active socket for user {username}')
#             return

#         sid = user_sid.sid
#         print(f'📡 Emitting status_update to SID {sid}')
#         await sio.emit("status_update", {
#             "id": invoice_id,
#             "percentage": percentage,
#             "status": status
#         }, to=sid)
    