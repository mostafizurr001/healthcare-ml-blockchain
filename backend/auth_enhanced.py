from datetime import datetime, timedelta
from typing import Optional, List
from fastapi import Depends, HTTPException, status, Security
from fastapi.security import OAuth2PasswordBearer, SecurityScopes
from jose import JWTError, jwt, ExpiredSignatureError
from passlib.context import CryptContext
from pydantic import BaseModel, ValidationError
import os
from dotenv import load_dotenv
import logging
import redis
from typing import Set

load_dotenv()

# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 30

# Redis configuration for token blacklist
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    db=0
)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Permissions:
    READ_PATIENT = "read:patient"
    WRITE_PATIENT = "write:patient"
    READ_RECORDS = "read:records"
    WRITE_RECORDS = "write:records"
    ADMIN = "admin"

class Role:
    DOCTOR = {Permissions.READ_PATIENT, Permissions.WRITE_PATIENT, 
              Permissions.READ_RECORDS, Permissions.WRITE_RECORDS}
    NURSE = {Permissions.READ_PATIENT, Permissions.READ_RECORDS}
    ADMIN = {Permissions.ADMIN}

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    scopes: List[str] = []
    exp: datetime

class User(BaseModel):
    username: str
    email: str
    role: str
    permissions: Set[str]
    disabled: Optional[bool] = None
    failed_attempts: int = 0
    last_login: Optional[datetime] = None

class UserInDB(User):
    hashed_password: str

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="token",
    scopes={
        Permissions.READ_PATIENT: "Read patient information",
        Permissions.WRITE_PATIENT: "Modify patient information",
        Permissions.READ_RECORDS: "Read medical records",
        Permissions.WRITE_RECORDS: "Create/modify medical records",
        Permissions.ADMIN: "Administrative access"
    }
)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_tokens(data: dict, scopes: List[str]) -> Token:
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh_token_expires = timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode = data.copy()
    to_encode.update({"scopes": scopes})
    
    # Create access token
    access_expire = datetime.utcnow() + access_token_expires
    to_encode["exp"] = access_expire
    access_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    # Create refresh token
    refresh_expire = datetime.utcnow() + refresh_token_expires
    to_encode["exp"] = refresh_expire
    to_encode["refresh"] = True
    refresh_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer"
    )

async def verify_token(
    security_scopes: SecurityScopes,
    token: str = Depends(oauth2_scheme)
) -> TokenData:
    if security_scopes.scopes:
        authenticate_value = f'Bearer scope="{security_scopes.scope_str}"'
    else:
        authenticate_value = "Bearer"
        
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": authenticate_value},
    )
    
    try:
        # Check if token is blacklisted
        if redis_client.get(f"blacklist:{token}"):
            raise credentials_exception
            
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        token_scopes = payload.get("scopes", [])
        exp = datetime.fromtimestamp(payload.get("exp"))
        
        if username is None:
            raise credentials_exception
            
        for scope in security_scopes.scopes:
            if scope not in token_scopes:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Not enough permissions",
                    headers={"WWW-Authenticate": authenticate_value},
                )
                
        return TokenData(username=username, scopes=token_scopes, exp=exp)
        
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": authenticate_value},
        )
    except (JWTError, ValidationError):
        raise credentials_exception

async def get_current_user(
    token_data: TokenData = Security(verify_token, scopes=[])
) -> User:
    # This function would typically query your user database
    # For demonstration, we're returning a mock user
    return User(
        username=token_data.username,
        email=f"{token_data.username}@example.com",
        role="doctor",
        permissions=set(token_data.scopes)
    )

def invalidate_token(token: str) -> None:
    """Add token to blacklist in Redis"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        exp = payload.get("exp")
        if exp:
            ttl = exp - datetime.utcnow().timestamp()
            if ttl > 0:
                redis_client.setex(f"blacklist:{token}", int(ttl), "1")
    except (JWTError, ValidationError):
        pass

def require_permissions(required_permissions: Set[str]):
    async def permission_checker(
        current_user: User = Security(get_current_user, scopes=list(required_permissions))
    ) -> User:
        for permission in required_permissions:
            if permission not in current_user.permissions:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Missing permission: {permission}"
                )
        return current_user
    return permission_checker