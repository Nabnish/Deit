from fastapi import APIRouter, Depends, HTTPException, Request
from bson import ObjectId
from pydantic import BaseModel,Field
from typing import List
from ..model import models
import os
import httpx
from fastapi import APIRouter, HTTPException, Request
from typing import Literal
from typing import Annotated, Literal
from pydantic import BaseModel, StringConstraints
from bson.errors import InvalidId
from pymongo.errors import DuplicateKeyError
from datetime import datetime , date , timezone

from ..auth import CurrentUser , admin_gateway

router = APIRouter(prefix="/api/v1/client",tags=["client"] , dependencies =[Depends(admin_gateway)] )


@router.post("/insert",response_model = models.Client)
async def insert_Client(request: Request, payload: models.ClientCreate):
  
    client = payload.model_dump(mode="json")
    client["CreatedAt"] = datetime.now(timezone.utc)
    try:
        client["user_id"] = ObjectId(client["user_id"])
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid user id")
    check = await request.app.mongodb["Users"].find_one({"_id": client["user_id"]})
    if check is None:
        raise HTTPException(status_code=404, detail="user doesn't exist")
    if len(client["name"] ) <1:
        raise HTTPException(status_code=400, detail="enter a valid name")
    try:
        result = await request.app.mongodb["Client"].insert_one(client)
        inserted_client = await request.app.mongodb["Client"].find_one({"_id": result.inserted_id})
        return inserted_client
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="client with this name already exists")

@router.get("/display/all", response_model=list[models.Client] )
async def display_Client(request : Request ):
    result = await request.app.mongodb["Client"].find().to_list(None)
    if not result :
        raise HTTPException(status_code=404 , detail="Clients not found")
    return result    

@router.get("/display/{client_id}", response_model=models.Client)
async def display_client(client_id : str , request : Request ):
        try:
            cid = ObjectId(client_id)
        except InvalidId:
            raise HTTPException(status_code=400, detail="Invalid id")
        result = await request.app.mongodb["Client"].find_one({"_id": cid})
        if not result :
            raise HTTPException(status_code=404 , detail="client not found")
        return result  

@router.delete("/delete/{client_id}", response_model=dict)
async def delete_Client(client_id : str, request: Request ):
    try:
        cid = ObjectId(client_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid id")
    result =  await request.app.mongodb["Client"].delete_one({"_id":cid})
    if result.deleted_count == 0 :
        raise HTTPException(status_code=404 , detail="client not found")
    return {"message" : "successfully deleted"}

@router.put("/update/{client_id}", response_model = models.Client  )
async def update_Client(client_id: str, request : Request,  payload : models.ClientUpdate ):
    try:
        cid = ObjectId(client_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid id")
    updates = payload.model_dump(exclude_unset=True, mode="json")

    mongo_updates = {}

    for key, value in updates.items():
        if isinstance(value, dict):
            for subkey, subvalue in value.items():
                mongo_updates[f"{key}.{subkey}"] = subvalue
        else:
            mongo_updates[key] = value

    updated_result = await request.app.mongodb["Client"].update_one({"_id": cid},{"$set": mongo_updates})
    if updated_result.modified_count == 0:
        raise HTTPException(status_code=404, detail="User not found or no update needed")
    updated_client = await request.app.mongodb["Client"].find_one({"_id": cid})
    return updated_client