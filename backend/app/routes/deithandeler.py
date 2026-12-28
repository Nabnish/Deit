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

router = APIRouter(prefix="/api/v1/deit",tags=["deit"] , dependencies =[Depends(admin_gateway)] )

@router.post("/insert", response_model=models.Diet_table)
async def create_deit(request  : Request , payload: models.Diet_tableCreate):
    deit = payload.model_dump(mode="json" , by_alias=True)
    deit["created_at"] = datetime.now(timezone.utc)
    try:
        deit["client_id"] = ObjectId(deit["client_id"])
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid client id")
    check = await request.app.mongodb["Client"].find_one({"_id": deit["client_id"]})
    if check is None:
        raise HTTPException(status_code=404, detail="client doesn't exist")
    result  = await request.app.mongodb["Diet_table"].insert_one(deit)
         
    inserted_result  = await  request.app.mongodb["Diet_table"].find_one({"_id": result.inserted_id})
    return inserted_result

@router.put("/update/{deit_id}", response_model = models.Diet_table)
async def update_diet( request : Request, payload : models.Diet_tableUpdate , deit_id: str):
      try:
                 did = ObjectId(deit_id)
      except InvalidId:
                 raise HTTPException(status_code=400, detail="Invalid id")
      
      updated_result = await request.app.mongodb["Diet_table"].update_one({"_id": did}, {"$set": payload.model_dump(exclude_unset=True, mode = 'json', by_alias=True)})
      if updated_result.modified_count == 0:
              raise HTTPException(status_code=404, detail="diet chart not found or no update needed")
      updated_food = await request.app.mongodb["Diet_table"].find_one({"_id": did})
      return updated_food

@router.delete("/delete/{diet_id}", response_model = dict)
async def delete_diet(request  : Request , diet_id  : str):
      try:
                       did = ObjectId(diet_id)
      except InvalidId:
                       raise HTTPException(status_code=400, detail="Invalid id")
      result =  await request.app.mongodb["Diet_table"].delete_one({"_id":did})
      if result.deleted_count == 0 :
              raise HTTPException(status_code=404 , detail="diet chart not found")
      return {"message" : "successfully deleted"}

@router.get("/display/all",  response_model= list[models.Diet_table])
async def display_diets(request : Request):
    result = await request.app.mongodb["Diet_table"].find().to_list(None)
    if not result :
        raise HTTPException(status_code=404 , detail="diet chart not found")
    return result    


@router.get("/display/{deit_id}", response_model=models.Diet_table)
async def display_diet(deit_id : str , request: Request):
        try:
            did = ObjectId(deit_id)
        except InvalidId:
            raise HTTPException(status_code=400, detail="Invalid id")
        result = await request.app.mongodb["Diet_table"].find_one({"_id": did})
        if not result :
            raise HTTPException(status_code=404 , detail="deit chart not found")
        return result  
