# --------------------------- standard / third-party imports ---------------------------
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse

import httpx

# --------------------------- local imports ---------------------------
from app.schemas.user import (
    UserCreate,
    UserRead,
    Userdata,
    TokenSchema,
    EmailSchema,
    RefreshToken,
    UserLogin,
    ResetLinkSchema,
    CompanySchema,
    UserCompanieslist
)
from app.services.user_service import UserService
from app.dependencies import get_user_service, get_current_user
from app.core.config import settings


# --------------------------- User router setup ---------------------------
router = APIRouter(
    prefix='/account',
    tags=['account'],
)


# --------------------------- Authentication ---------------------------
@router.post("/signup/")
async def register_user(user: UserCreate, service: UserService = Depends(get_user_service)):
    return await service.create_user(user)

@router.post("/login/", response_model=TokenSchema)
async def login(user: UserLogin, service: UserService = Depends(get_user_service)):
    return await service.authenticate_user(user)

@router.post("/auth/login/",response_model=TokenSchema)
async def form_login(form_data: OAuth2PasswordRequestForm = Depends(),service:UserService=Depends(get_user_service)):
    user=Userdata(email=form_data.username,password=form_data.password)
    return await service.authenticate_user_by_form(user)


# --------------------------- Email Confirmation & Password Reset ---------------------------
@router.get('/confirm-email/{token}/')
async def confirm_email(token:str,service:UserService=Depends(get_user_service)):
    return await service.email_confirmation(token)

@router.post('/resend-email/')
async def resend_email(email:EmailSchema,service:UserService=Depends(get_user_service)):
    return await service.email_resend(email)


# --------------------------- Token Handling ---------------------------
@router.post('/refresh/token/')
async def refresh_token(refresh_token:RefreshToken,service:UserService=Depends(get_user_service)):
    return await service.get_access_token(refresh_token)


# --------------------------- Password Reset ---------------------------
@router.post('/forgotpassword/')
async def forgot_password(data:ResetLinkSchema,service:UserService=Depends(get_user_service)):
   return await service.forgot_password(data.token,data.password)

@router.post('/reset-link/')    
async def reset_link(email:EmailSchema,service:UserService=Depends(get_user_service)):
    return await service.send_reset_link(email)


# --------------------------- Client ID Check ---------------------------
@router.get("/api/check-client-id")
async def check_client_id():
    client_id = settings.client_id
    
    if not client_id:
        return {"status": "error", "message": "Client ID not configured"}
    
    try:
        # Get Google's OAuth2 configuration
        async with httpx.AsyncClient() as client:
            response = await client.get("https://accounts.google.com/.well-known/openid-configuration")
            
        if response.status_code != 200:
            return {"status": "error", "message": "Failed to get Google OAuth configuration"}
            
        # Get token info endpoint from the discovery document
        token_info_endpoint = response.json().get("tokeninfo_endpoint")
        
        if not token_info_endpoint:
            # Alternative endpoint if not found in discovery document
            token_info_endpoint = "https://oauth2.googleapis.com/tokeninfo"
        
        # Query for client ID information
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{token_info_endpoint}?client_id={client_id}")
        
        # Status code 400 means the client ID doesn't exist
        if response.status_code == 400:
            return {"status": "invalid", "message": "Client ID does not exist or is invalid"}
        
        # This will generally return a 400 because we're not providing a token,
        # but it confirms the client ID format is correct
        return {"status": "valid", "message": "Client ID format is valid"}
        
    except Exception as e:
        return {"status": "error", "message": f"Error checking client ID: {str(e)}"}


# --------------------------- Companies Management ---------------------------
@router.post('/add/company/')
async def add_company(company_name:CompanySchema,
                      service:UserService=Depends(get_user_service),
                      current_user:str=Depends(get_current_user)):
    return await service.add_user_company(company_name,current_user)

@router.post('/list/companies')
async def list_companies(current_user:str=Depends(get_current_user),service:UserService=Depends(get_user_service)):
    return await service.list_all_companies(current_user)


# --------------------------- Google OAuth2 Integration ---------------------------
# @router.get('/google/login/')
# def google_login():
#     params={
#         "client_id": settings.client_id,
#         "redirect_uri": settings.redirect_url,  
#         "response_type": "code",
#         "scope": "openid email profile",
#         "access_type": "offline",
#         "prompt": "consent",
#         }
#     print(type(params))
#     params_string=urlencode(params)
#     url=f"https://accounts.google.com/o/oauth2/auth?{params_string}"
#     return RedirectResponse(url)
# @router.get('/auth/google/')
# async def auth_google(code: str,service:UserService=Depends(get_user_service)):
#     token_url = "https://oauth2.googleapis.com/token"
#     data = {
#         "code": code,
#         "client_id":settings.client_id,
#         "client_secret": settings.client_secret,
#         "redirect_uri": settings.redirect_url,
#         "grant_type": "authorization_code",
#     }
#     response = requests.post(token_url, data=data)
#     access_token = response.json().get("access_token")
    
#     user_info = requests.get("https://www.googleapis.com/oauth2/v1/userinfo", headers={"Authorization": f"Bearer {access_token}"})
#     return await service.google_authenticate