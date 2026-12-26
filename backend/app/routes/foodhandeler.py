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

from ..auth import admin_gateway

router = APIRouter(prefix="/api/v1/food",tags=["food"] , dependencies =[Depends(admin_gateway)])

@router.get("/display/all",  response_model= list[models.food])
async def display_foods(request : Request):
    result = await request.app.mongodb["food"].find().to_list(None)
    if not result :
        raise HTTPException(status_code=404 , detail="Clients not found")
    return result    


@router.get("/display/{food_id}", response_model=models.food)
async def display_food(food_id : str , request: Request):
        try:
            fid = ObjectId(food_id)
        except InvalidId:
            raise HTTPException(status_code=400, detail="Invalid id")
        result = await request.app.mongodb["food"].find_one({"_id": fid})
        if not result :
            raise HTTPException(status_code=404 , detail="Food item not found")
        return result  


@router.post("/insert", response_model=models.food)
async def create_food(request : Request , payload : models.FoodCreate):
     food = payload.model_dump(mode = 'json')
     food["createdAt"] = datetime.now(timezone.utc)
     if len(food["title"]) <=0  :
          raise HTTPException(status_code=400 ,  detail= "Enter valid title")
     result  = await request.app.mongodb["food"].insert_one(food)
     
     inserted_result  = await  request.app.mongodb["food"].find_one({"_id": result.inserted_id})
     return inserted_result

@router.put("/update/{food_id}", response_model = models.food)
async def update_food( request : Request, payload : models.FoodUpdate , food_id: str):
      try:
                 fid = ObjectId(food_id)
      except InvalidId:
                 raise HTTPException(status_code=400, detail="Invalid id")
      
      updated_result = await request.app.mongodb["food"].update_one({"_id": fid}, {"$set": payload.dict(exclude_unset=True)})
      if updated_result.modified_count == 0:
              raise HTTPException(status_code=404, detail="Food not found or no update needed")
      updated_food = await request.app.mongodb["food"].find_one({"_id": fid})
      return updated_food

@router.delete("/delete/{food_id}", response_model = dict)
async def delete_food(request  : Request , food_id  : str):
      try:
                       fid = ObjectId(food_id)
      except InvalidId:
                       raise HTTPException(status_code=400, detail="Invalid id")
      result =  await request.app.mongodb["food"].delete_one({"_id":fid})
      if result.deleted_count == 0 :
              raise HTTPException(status_code=404 , detail="food not found")
      return {"message" : "successfully deleted"}