# app/core/config.py

from pydantic_settings import BaseSettings
from dotenv import load_dotenv
from pydantic import Field, computed_field

from pathlib import Path
import os
load_dotenv(override=True)
BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    MYSQL_USER: str
    MYSQL_PASSWORD: str
    DB_HOST: str
    DB_PORT: int
    MYSQL_DATABASE: str
    api_url: str
    api_key: str
    model: str
    DEBUG: bool = True
    ALGORITHM:str

    SECRET_KEY: str = 'django-insecure-@j6)+gc8g4gb&izp)&bo*t6w19f!@-mc+e0u@l!j9x6x&(ii^='
    # DATABASE_URL:str = f"mysql+asyncmy://{self.db_user}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    CORS_ALLOW_ALL_ORIGINS: bool = True
    MEDIA_URL: str = "invoice_images/"
    MEDIA_ROOT: str = os.path.join(BASE_DIR, "invoice_images")
    hosted_api_url:str
    tally_url:str
    frontend_url:str
    client_id:str
    client_secret:str
    redirect_url:str
    BANK_STATEMENT_PARSER: str | int = 3 # Options: 1=gemini, 2=regex, 3=ollama (also accepts names)
    OLLAMA_URL: str = "http://127.0.0.1:11434/api/chat"
    OLLAMA_MODEL: str = "llama3.2:latest"
    

    class Config:
        env_file = ".env"
        extra = "allow"


    @computed_field
    def DATABASE_URL(self) -> str:
        return f"mysql+asyncmy://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.MYSQL_DATABASE}"

settings = Settings()
class MailSettings(BaseSettings):
    
    mail_username: str
    mail_password: str
    mail_from: str
    mail_port: int
    mail_server: str
    mail_starttls: bool=True
    mail_ssl_tls: bool=False

    class Config:
        env_file = ".env"
        extra = "allow"

mail_settings = MailSettings()
