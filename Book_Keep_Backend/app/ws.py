from fastapi import WebSocket
class connectionmanager():
    def __init__(self):
        self.active_connectons:dict[str,WebSocket]={}
    async def connect(self,websocket:WebSocket,user_id:str):
        await websocket.accept()
        self.active_connectons[user_id]=websocket
    def disconnect(self,user_id):
        self.active_connectons.pop(user_id)
    async def send_invoice_status(self,user_id:str,invoice_id:int,percentage:str):
        websocket=self.active_connectons[user_id]
        if websocket:
            await websocket.send_json({
                "invoiceId":invoice_id,
                "percentage":str
                 })
            

ws=connectionmanager()

                
           