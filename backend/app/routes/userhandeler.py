from fastapi import APIRouter, Depends, HTTPException, Request
from bson import ObjectId
from pydantic import BaseModel,Field
from typing import List
from ..model import models
import os
import re
import httpx
from fastapi import APIRouter, HTTPException, Request
from typing import Literal
from typing import Annotated, Literal
from pydantic import BaseModel, StringConstraints
from bson.errors import InvalidId
from pymongo.errors import DuplicateKeyError
from datetime import datetime , date , timezone , timedelta

from fastapi.security import OAuth2PasswordRequestForm 

from ..auth import create_access_token , hash_password,verify_access_token,verify_password, oauth2_scheme


router = APIRouter(prefix="/api/v1/users",tags=["users"])


class UserCreate(BaseModel):
    username:  Annotated[str, StringConstraints(strip_whitespace=True)] | None = None
    password_hash: str | None = None
    role: Literal["admin","client"] | None = None


@router.post("/insert",response_model = models.Users)
async def insert_User(request: Request, payload: UserCreate):
  
    user = payload.model_dump()
    user["CreatedAt"] = datetime.now(timezone.utc)
    if len(user["username"] ) <1:
        raise HTTPException(status_code=400, detail="enter a valid username")
    check = await request.app.mongodb["Users"].find_one({"username": {"$regex": f"^{re.escape(user["username"])}$", "$options": "i"}})
    if check:
        raise HTTPException(status_code=400, detail="username already taken")
    try:
        user["password_hash"] = hash_password(user["password_hash"])
        result = await request.app.mongodb["Users"].insert_one(user)
        inserted_user = await request.app.mongodb["Users"].find_one({"_id": result.inserted_id})
        return inserted_user
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="User with this username already exists")

@router.post("/token", response_model=models.token)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], request : Request):
    result = await request.app.mongodb["Users"].find_one({"username": {"$regex": f"^{re.escape(form_data.username)}$", "$options": "i"}})

    if not result or not verify_password(form_data.password, result["password_hash"]):
        raise HTTPException(
            status_code=400,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

 
    access_token_expires = timedelta(minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")))
    access_token = create_access_token(
        data={"sub": str(result["_id"])},
        expires_delta=access_token_expires,
    )
    return models.token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=models.Users)
async def display_me(token: Annotated[str, Depends(oauth2_scheme)], request : Request):
    user_id = verify_access_token(token)
    if user_id is None:
        raise HTTPException(status_code=401, detail= "unauthorized")
    result = await request.app.mongodb["Users"].find_one({"_id":ObjectId(user_id)})
    if result is None:
        raise HTTPException(status_code=404, detail="user not found")
    return result

@router.get("/display/all", response_model=list[models.Users])
async def display_users(request : Request):
    result = await request.app.mongodb["Users"].find().to_list(None)
    if not result :
        raise HTTPException(status_code=404 , detail="users not found")
    return result    

@router.get("/display/{user_id}", response_model=models.Users)
async def display_user(user_id : str , request : Request):
        try:
            uid = ObjectId(user_id)
        except InvalidId:
            raise HTTPException(status_code=400, detail="Invalid id")
        result = await request.app.mongodb["Users"].find_one({"_id": uid})
        if not result :
            raise HTTPException(status_code=404 , detail="users not found")
        return result  

@router.delete("/delete/{user_id}", response_model=dict)
async def delete_user(user_id : str, request: Request):
    try:
        uid = ObjectId(user_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid id")
    result =  await request.app.mongodb["Users"].delete_one({"_id":uid})
    if result.deleted_count == 0 :
        raise HTTPException(status_code=404 , detail="users not found")
    return {"message" : "successfully deleted"}

@router.put("/update/{user_id}", response_model = models.Users)
async def update_user(user_id: str, request : Request,  payload : UserCreate):
    try:
        uid = ObjectId(user_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid id")
    updated_result = await request.app.mongodb["Users"].update_one({"_id": uid}, {"$set": payload.dict(exclude_unset=True)})
    if updated_result.modified_count == 0:
        raise HTTPException(status_code=404, detail="User not found or no update needed")
    updated_user = await request.app.mongodb["Users"].find_one({"_id": uid})
    return updated_user