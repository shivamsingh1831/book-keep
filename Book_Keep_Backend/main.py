# --------------------------- standard / third-party imports starts---------------------------
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

import socketio

#  --------------------------- local imports ---------------------------
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.api.v1.invoices import router
from app.api.v1.user import router as user_router
from app.api.v1.bank import router as bank_router
from app.sockets.socket import so as sio


# --------------------------- FastAPI app initialization ---------------------------
app = FastAPI()


# --------------------------- CORS middleware setup ---------------------------
if settings.CORS_ALLOW_ALL_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


# --------------------------- Static files setup ---------------------------
app.mount(
        f"/{settings.MEDIA_URL.strip('/')}",
        StaticFiles(directory=settings.MEDIA_ROOT), 
        name="media"
)


# --------------------------- Socket.IO setup ---------------------------
socket_app = socketio.ASGIApp(sio)
app.mount("/socket.io/", socket_app)


# --------------------------- API routers inclusion ---------------------------
app.include_router(router)
app.include_router(user_router)
app.include_router(bank_router)


# --------------------------- Tally Integration Router ---------------------------
# app.include_router(tallyintegration.router, prefix="/tallyintegration", tags=["Tally Integration"])


# --------------------------- Database connection test endpoint ---------------------------
@app.get("/ping-db")
async def ping_db():
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))  
        return {"status": "Database connected successfully"}
    except Exception as e:
        return {"status": "Database connection failed", "error": str(e)}


# --------------------------- Startup event to create tables ---------------------------
@app.on_event("startup")
async def on_startup():
    from app.utils import background_func
    async with engine.begin() as conn:
        # Use conn.run_sync to run the sync method on the async engine
        await conn.run_sync(Base.metadata.create_all)
