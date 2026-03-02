from jose import jwt,JWTError,ExpiredSignatureError
from passlib.context import CryptContext
import requests
import requests
from datetime import datetime, timedelta
from app.core.config import settings
from itsdangerous import URLSafeTimedSerializer,BadTimeSignature,SignatureExpired
from pydantic import EmailStr
from app.constants import access_time,refresh_time
from app.schemas.user import RefreshToken

token_algo=URLSafeTimedSerializer(secret_key=settings.SECRET_KEY,salt='Email_Verification_&_Forgot_password')

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
import pytz
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, type:int,expires_delta: timedelta) -> str:
    to_encode = data.copy()
    to_encode.update({"exp": datetime.now(pytz.utc) + expires_delta,"type":type})
  
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

# def create_refresh_token(data: dict, type:int,expires_delta: timedelta) -> str:
#     to_encode = data.copy()
#     to_encode.update({"exp": datetime.now(pytz.utc) + expires_delta,"type":type})
# def create_refresh_token(data: dict, expires_delta: timedelta = timedelta(hours=24))->str:
def decode_token(refresh_token:RefreshToken):
    try:
        decoded_data=jwt.decode(refresh_token.refresh_token,settings.SECRET_KEY,algorithms=settings.ALGORITHM)
        return decoded_data
    except ExpiredSignatureError:
        return None
    except JWTError:
        return None

def token(email:EmailStr):
    token=token_algo.dumps(email)
    return token 
def verify_token(token:str):
    try:
        email=token_algo.loads(token,max_age=1800)
        return {'email':email,'check':True}
    except SignatureExpired:
        print("Sign")
        return None
    except BadTimeSignature:
        print("Bad")
        return None
    except Exception as e:
        print("Exc: ", e)
        return None
AUTH0_DOMAIN = "dev-0jjikbsqpk0yn7q1.us.auth0.com"
ALGORITHMS = ["RS256"]

def get_auth0_public_key(token: str):
    jwks_url = f"https://{AUTH0_DOMAIN}/.well-known/jwks.json"
    jwks = requests.get(jwks_url).json()
    unverified_header = jwt.get_unverified_header(token)
    print(unverified_header)

    for key in jwks["keys"]:
        if key["kid"] == unverified_header["kid"]:
            # Return key in format expected by jwt.decode
            return {
                "kty": key["kty"],
                "kid": key["kid"],
                "use": key["use"],
                "n": key["n"],
                "e": key["e"]
            }

    raise Exception("Public key not found.")

def verify_auth0_token(token: str):
    rsa_key = get_auth0_public_key(token)
    unverified_claims = jwt.get_unverified_claims(token)
    print("Unverified claims:", unverified_claims)
    payload = jwt.decode(
        token,
        key=rsa_key,
        algorithms=ALGORITHMS,
        audience=settings.client_id,
        issuer=f"https://{AUTH0_DOMAIN}/"
    )
    return payload
def verify_jwt(token:str):
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=settings.ALGORITHM)
            username = payload.get("sub")
           
            
       
        except ExpiredSignatureError:
            return None
            
   
        return username