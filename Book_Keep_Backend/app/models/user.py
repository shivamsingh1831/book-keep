from sqlalchemy import Column, Integer, String, Boolean, DateTime,ForeignKey
from app.db.base import Base
from sqlalchemy.orm import Mapped, mapped_column
import datetime


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=True)   
    is_oauth_user: Mapped[bool] = mapped_column(Boolean, default=False)
    oauth_provider: Mapped[str] = mapped_column(String(50), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime.datetime] = mapped_column(default=datetime.datetime.utcnow)


class UserCompanies(Base):
     __tablename__ = "usercompanies"
     id: Mapped[int] = mapped_column(primary_key=True, index=True)
     user=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),nullable=False)
     company_name:Mapped[str]=mapped_column(String(255),nullable=False)
class SessionId(Base):
     __tablename__ = "sessionid"
     id: Mapped[int] = mapped_column(primary_key=True, index=True)
     user=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),nullable=False)
     sid:Mapped[str]=mapped_column(String(255),nullable=False)

     