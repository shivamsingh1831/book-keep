from sqlalchemy.future import select

from sqlalchemy import func,delete,literal,cast,BINARY
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User,UserCompanies,SessionId
from app.schemas.user import UserCreate,UserCompanieslist
from app.utils.security import get_password_hash

class UserCRUD:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_email(self, email: str)->User:
        result = await self.session.execute(select(User).where(User.email == email))
        
    
        return result.scalar_one_or_none()
    
    

    async def create_user(self, user_data: UserCreate):
        hashed_password = get_password_hash(user_data.password)
        new_user = User(email=user_data.email, hashed_password=hashed_password)
        self.session.add(new_user)
        await self.session.commit()
        await self.session.refresh(new_user)
        
        return new_user
    async def verify_user(self,user:User):
        if user.is_verified:
            return None
        user.is_verified=True
        await self.session.commit()
        return user
    async def change_password(self, email: str, password: str):
        hashed_password = get_password_hash(password)
        user = await self.get_by_email(email)
        if not user:
            return None
        else:
            user.hashed_password = hashed_password
            
            await self.session.commit()
            await self.session.refresh(user)  # Optional: refresh user state
            return user
    async def create_user_google(self,user:dict):
        new_user=User(email=user['email'],is_verified=user['verified'],is_oauth_user=True,oauth_provider="google")
        self.session.add(new_user)
        await self.session.commit()
        await self.session.refresh(new_user)

    async def create_company(self,company_name:str,id:int):

        new_company=UserCompanies(company_name=company_name,user=id)
        self.session.add(new_company)
        await self.session.commit()
        await self.session.refresh(new_company)
        return new_company
    
    async def companies_list(self,id:int):
        print(id)
        query=select(UserCompanies).where(UserCompanies.user==id)
        companies=await self.session.execute(query)
        company_names=companies.scalars().all()
        company_names=[row.company_name for row in company_names]
        print(company_names)
        print(UserCompanies.__tablename__)
        return UserCompanieslist(companies=company_names)

    async def get_by_name(self, company: str,user:int)->UserCompanies:
        print(user)
        result = await self.session.execute(
            select(UserCompanies).where(UserCompanies.user == user,func.binary(UserCompanies.company_name) == company))

        # result=[row.company_name for row in result]
        # print(result)
        return result.scalar_one_or_none()
    async def save_sid(self, sid: str, user: int):
        print(sid)
        session_obj = SessionId(sid=sid, user=user)
        self.session.add(session_obj)

        await self.session.commit()
        await self.session.refresh(session_obj)
        return session_obj

      
        
           

    async def get_sid(self,username:str):
        user_sid=await self.session.execute(select(SessionId).where(SessionId.user==username))
        return user_sid.scalars().all()
    async def delete_by_sid(self,sid:str):
        user_sid = await self.session.execute(delete(SessionId).where(SessionId.sid == sid))
        await self.session.commit()

    async def get_company_id(self,company_name:str,user:int):
        company_name_bytes=company_name.encode("utf-8")
        company=await self.session.execute(select(UserCompanies).where(cast(UserCompanies.company_name,BINARY)==company_name_bytes).filter(UserCompanies.user==user))
        print(company)
        return company.scalar_one_or_none()
