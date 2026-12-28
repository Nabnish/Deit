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

from ..auth import admin_gateway , CurrentUser

router = APIRouter(prefix="/api/v1/me",tags=["me"] )


@router.get("/client", response_model=models.Client)
async def get_client( request : Request , currentuser: CurrentUser):
    try:
        cid = ObjectId(currentuser["_id"])
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid id")
    result = await request.app.mongodb["Client"].find_one({"user_id": cid})
    if not result :
        raise HTTPException(status_code=404 , detail="client not found")
    return result  

