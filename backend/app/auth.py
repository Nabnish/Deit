from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from pwdlib import PasswordHash 
from datetime import UTC , datetime, timedelta
import os
from typing import Annotated
from fastapi import Depends,HTTPException,status, Request
from .model import models
from pydantic import Field 
from bson import ObjectId

password_hash = PasswordHash.recommended()
oauth2_scheme  = OAuth2PasswordBearer(tokenUrl="api/v1/token")

def hash_password(password:str) ->  str:
    return password_hash.hash(password)

def verify_password(plain_password:str, hashed_password:str) -> bool:
    return password_hash.verify(plain_password,hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(
            minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES","30")),
        )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        os.getenv("SECRET_KEY"),
        algorithm=os.getenv("ALGORITHM"),
    )
    return encoded_jwt


def verify_access_token(token: str) -> str | None:
    """Verify a JWT access token and return the subject (user id) if valid."""
    try:
        payload = jwt.decode(
            token,
            os.getenv("SECRET_KEY"),
            algorithms=[os.getenv("ALGORITHM")],
            options={"require": ["exp", "sub"]},
        )
    except JWTError:
        return None
    else:
        return payload.get("sub")

async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    request : Request
) -> models.Users:
    user_id = verify_access_token(token)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        user_object_id = ObjectId(user_id)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    result = await request.app.mongodb["Users"].find_one({"_id":user_object_id})
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return result


CurrentUser = Annotated[models.Users, Depends(get_current_user)]

def admin_gateway(currentuser : CurrentUser):
    if currentuser["role"] == "admin":
        return currentuser
    elif currentuser["role"] == "client":
        raise HTTPException(status_code=403 ,  detail= "unauthorized")
    else:
        raise HTTPException(status_code=403 , detail="invalid role")