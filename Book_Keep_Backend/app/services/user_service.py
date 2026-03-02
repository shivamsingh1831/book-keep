from fastapi import HTTPException, status
from jose import jwt
from app.crud.user import UserCRUD
from app.schemas.user import (UserCreate, TokenSchema,EmailSchema,RefreshToken,AccessToken,UserLogin,Userdata,CompanySchema)
from app.utils.security import verify_password, create_access_token,decode_token,verify_auth0_token
from app.messages import message
from fastapi.responses import JSONResponse
from app.utils import security,mail
from app.constants import access_type,refresh_type,access_time,refresh_time
from app.core.config import settings
from google.oauth2 import id_token
from google.auth.transport import requests


class UserService:
    def __init__(self, crud: UserCRUD):
        self.crud = crud

    async def create_user(self, user_data: UserCreate):
        existing_user = await self.crud.get_by_email(user_data.email)
        if existing_user:
            # raise HTTPException(status_code=400, detail=message.USER_EXISTS)
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message.USER_EXISTS}
                )
        user= await self.crud.create_user(user_data)
        if user:
            token=security.token(user_data.email)
            # print(token)
            
            email_verification_endpoint=f"{settings.hosted_api_url.rstrip('/')}/account/confirm-email/{token}/"
            mail_body = {
            "email": user_data.email,
            "project_name":'BookeepAi',
            "url": email_verification_endpoint,
        }

        email_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                .button {{
                    display: inline-block;
                    padding: 12px 24px;
                    font-size: 16px;
                    color: white;
                    background-color: #4CAF50;
                    text-decoration: none;
                    border-radius: 5px;
                }}
            </style>
        </head>
        <body>
            <p>Hello,</p>
            <p>Thank you for registering with <strong>{mail_body['project_name']}</strong>.</p>
            <p>Please verify your email address by clicking the button below:</p>
            <p>
                <a href="{mail_body['url']}" class="button">Verify Email</a>
            </p>
            <p>If you didn’t request this, you can ignore this email.</p>
            <p>Thanks,<br>The {mail_body['project_name']} Team</p>
        </body>
        </html>
        """
        mail_status=await mail.send_email(user_data.email,subject="Email Verification: Registration Confirmation",body=email_html) 


        return JSONResponse(status_code=status.HTTP_200_OK,content={'message':message.User_CREATED})

    # async def authenticate_user(self, user_data: UserLogin):
    #     user = await self.crud.get_by_email(user_data.email)
    #     if not user or not verify_password(user_data.password, user.hashed_password):
    #         # raise HTTPException(status_code=401, detail="Invalid credentials")
    #         return JSONResponse(
    #             status_code=status.HTTP_400_BAD_REQUEST,
    #             content={"message": message.INVALID_CREDENTIALS}
    #             )
    #     if not user.is_verified:
    #         return JSONResponse(
    #             status_code=status.HTTP_400_BAD_REQUEST,
    #             content={"message": message.EMAIL_NOT_VERIFIED}
    #             )
        

    #     access_token = create_access_token({"sub": user.email},access_type,access_time)
    #     refresh_token=create_access_token({"sub": user.email},refresh_type,refresh_time)

    #     return TokenSchema(access_token=access_token,refresh_token=refresh_token)
    async def authenticate_user(self, user_data: UserLogin):
        if not user_data.LoginType:
            user = await self.crud.get_by_email(user_data.email)
            if not user or not verify_password(user_data.password, user.hashed_password):
                # raise HTTPException(status_code=401, detail="Invalid credentials")
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"message": message.INVALID_CREDENTIALS}
                    )
            if not user.is_verified:
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"message": message.EMAIL_NOT_VERIFIED}
                    )

            access_token = create_access_token({"sub": user.email},access_type,access_time)
            refresh_token=create_access_token({"sub": user.email},refresh_type,refresh_time)
            # if user_data.remember_me_or_not:
            #     refresh_token=create_refresh_token({"sub": user.email},refresh_type,refresh_remember_time)
            # else:
            #     refresh_token=create_refresh_token({"sub": user.email},refresh_type,refresh_time)

            return TokenSchema(access_token=access_token,refresh_token=refresh_token)
        else:
            try:
                id_info=verify_auth0_token(user_data.googleToken)
                if id_info is None:
                    return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED,content={"message":"Invalid Token"})
                # print(id_info)
                user=await self.crud.get_by_email(id_info['email'])
                if user is not None:
                    access_token = create_access_token({"sub": id_info['email']},access_type,access_time)
                    refresh_token=create_access_token({"sub": id_info['email']},refresh_type,refresh_time)

                    # if user_data.remember_me_or_not:
                    #     refresh_token=create_refresh_token({"sub": user.email},refresh_type,refresh_remember_time)
                    # else:
                    #     refresh_token=create_refresh_token({"sub": user.email},refresh_type,refresh_time)
                    return TokenSchema(access_token=access_token,refresh_token=refresh_token)

                else:
                    user=self.crud.create_user_google(id_info)
                    access_token = create_access_token({"sub": id_info['email']},access_type,access_time)
                    refresh_token=create_access_token({"sub": id_info['email']},refresh_type,refresh_time)
                    # if user_data.remember_me_or_not:
                    #     refresh_token=create_refresh_token({"sub": user.email},refresh_type,refresh_remember_time)
                    # else:
                    #     refresh_token=create_refresh_token({"sub": user.email},refresh_type,refresh_time)

                    return TokenSchema(access_token=access_token,refresh_token=refresh_token)
            except Exception as e:
                print(e)
                return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST,content={"message":"Authentication Failed"})
    
    async def email_confirmation(self,token:str):
        token_data=security.verify_token(token)
        if not token_data:
            # raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail={'message':'Link Expired'})
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message.LINK_EXPIRED}
                )
        else:
            user=await self.crud.get_by_email(token_data['email'])
            if not user:
                raise JSONResponse(status=status.HTTP_400_BAD_REQUEST,content={"message":message.NOT_VALID_USER})
            
            
            
            user= await self.crud.verify_user(user)
            if not user:
                return JSONResponse(status_code=status.HTTP_200_OK,content={'message':message.EMAIL_VERIFIED})
            return JSONResponse(status_code=status.HTTP_200_OK,content={'message':message.EMAIL_SUCCESSFUL})
    async def email_resend(self,email:EmailSchema):
        existing_user = await self.crud.get_by_email(email.email)
        
        if not existing_user:
            # raise HTTPException(status_code=400, detail=message.USER_NOT_EXISTS)
            return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"message": message.USER_NOT_EXISTS}
                    )
        elif existing_user.is_verified==True:
            # raise HTTPException(status_code=400, detail=message.EMAIL_VERIFIED)
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message.EMAIL_VERIFIED}
                )
        
        else:
            token=security.token(email.email)
            print(token)
            
            email_verification_endpoint=f"{settings.hosted_api_url.rstrip('/')}/account/confirm-email/{token}/"
            mail_body = {
            "email": email.email,
            "project_name":'BookeepAi',
            "url": email_verification_endpoint,
        }

        email_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                .button {{
                    display: inline-block;
                    padding: 12px 24px;
                    font-size: 16px;
                    color: white;
                    background-color: #4CAF50;
                    text-decoration: none;
                    border-radius: 5px;
                }}
            </style>
        </head>
        <body>
            <p>Hello,</p>
            <p>Thank you for registering with <strong>{mail_body['project_name']}</strong>.</p>
            <p>Please verify your email address by clicking the button below:</p>
            <p>
                <a href="{mail_body['url']}" class="button">Verify Email</a>
            </p>
            <p>If you didn’t request this, you can ignore this email.</p>
            <p>Thanks,<br>The {mail_body['project_name']} Team</p>
        </body>
        </html>
        """
        mail_status=await mail.send_email(email.email,subject="Email Verification: Registration Confirmation",body=email_html) 


        return JSONResponse(status_code=status.HTTP_200_OK,content={'message':message.LINK_SENT})

        

    async def get_access_token(self,refresh_token:RefreshToken):
        print(refresh_token.refresh_token)
        decoded_data=decode_token(refresh_token)
        if decoded_data is not None and decoded_data['type']==1:
            print(decoded_data.get('sub'))
            
            access_token=create_access_token({"sub":decoded_data.get('sub')},access_type,access_time)
            return AccessToken(access_token=access_token)
        else:
            return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED,content={"message":"Not a Valid Token"})

    async def forgot_password(self,token:str,password:str):
        
        token_data=security.verify_token(token)
        print(token_data['email'])
        existing_user = await self.crud.get_by_email(token_data['email'])
        if existing_user is not None:
            user=await self.crud.change_password(token_data['email'],password)
            if user is None:
                return JSONResponse(status_code=status.HTTP_200_OK,content={"message":"password not changed"})

            return JSONResponse(status_code=status.HTTP_200_OK,content={"message":message.PASSWORD_CHANGED})
        else:
            return JSONResponse(status_code=status.HTTP_404_BAD_REQUEST,content={"message":message.USER_NOT_EXISTS})

    async def send_reset_link(self,email:EmailSchema):
        user=await self.crud.get_by_email(email.email)
        if user:
            token=security.token(email.email)
            # frontend_url='127.0.0.1'
            email_verification_endpoint=f'{settings.frontend_url}/reset-password/{token}'
            print(email_verification_endpoint)
            mail_body = {
            "email": email.email,
            "project_name":'BookeepAi',
            "url": email_verification_endpoint,
        }
        email_html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        .button {{
            display: inline-block;
            padding: 12px 24px;
            font-size: 16px;
            color: white;
            background-color: #4CAF50;
            text-decoration: none;
            border-radius: 5px;
        }}
    </style>
</head>
<body>
    <p>Hello,</p>
    <p>We received a request to reset your password for your <strong>{mail_body['project_name']}</strong> account.</p>
    <p>You can reset your password by clicking the button below:</p>
    <p>
        <a href="{mail_body['url']}" class="button">Reset Password</a>
    </p>
    <p>If you didn’t request a password reset, you can safely ignore this email.</p>
    <p>Thanks,<br>The {mail_body['project_name']} Team</p>
</body>
</html>
"""
        mail_status=await mail.send_email(email.email,subject="RESET LINK FOR EMAIL:change Password",body=email_html) 


        return JSONResponse(status_code=status.HTTP_200_OK,content={'message':message.RESET_LINK_SENT})
    

    async def authenticate_user_by_form(self, user_data: Userdata):
        
        user = await self.crud.get_by_email(user_data.email)
        if not user or not verify_password(user_data.password, user.hashed_password):
            # raise HTTPException(status_code=401, detail="Invalid credentials")
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message.INVALID_CREDENTIALS}
                )
        if not user.is_verified:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message.EMAIL_NOT_VERIFIED}
                )

        access_token = create_access_token({"sub": user.email},access_type,access_time)
        refresh_token=create_access_token({"sub": user.email},refresh_type,refresh_time)

        return TokenSchema(access_token=access_token,refresh_token=refresh_token)
    
    async def add_user_company(self,company_name:CompanySchema,current_user:str):
        try:
            if current_user is None:
                return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED,content={"message":message.USER_NOT_AUTHENTICATED})
            user=await self.crud.get_by_email(current_user)
            companies_list=await self.crud.companies_list(user.id)
            
            
            for company in company_name.company:
                if company not in companies_list.companies:
                    company_created=await self.crud.create_company(company,user.id)
            
            return JSONResponse(status_code=status.HTTP_200_OK,content={"message":message.COMPANY_CRETAED})
            
        except Exception as e:
                return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST,content={"message":message.ERROR_OCCURED_COMPANY})

    async def list_all_companies(self,current_user:str):
        user=await self.crud.get_by_email(current_user)
        
        companies=await self.crud.companies_list(user.id)
        print(companies)
        return companies