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

from ..auth import create_access_token , hash_password,verify_access_token,verify_password, oauth2_scheme , CurrentUser , admin_gateway


router = APIRouter(prefix="/api/v1/users",tags=["users"] , dependencies =[Depends(admin_gateway)])


class UserCreate(BaseModel):
    username:  Annotated[str, StringConstraints(strip_whitespace=True)] | None = None
    password: str | None = None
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
        user["password"] = hash_password(user["password"])
        result = await request.app.mongodb["Users"].insert_one(user)
        inserted_user = await request.app.mongodb["Users"].find_one({"_id": result.inserted_id})
        return inserted_user
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="User with this username already exists")

@router.get("/display/all", response_model=list[models.Users] )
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