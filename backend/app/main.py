from fastapi import FastAPI
import os
from .routes import userhandeler, clienthandeler, foodhandeler , mehandeler , deithandeler


from fastapi.security import OAuth2PasswordRequestForm 
from .model import models
from .auth import create_access_token , hash_password,verify_access_token,verify_password, oauth2_scheme
from fastapi import APIRouter, Depends, HTTPException, Request
from typing import Annotated
from fastapi import Depends,HTTPException,status, Request
from .model import models
from pydantic import Field 
from bson import ObjectId

from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime , date , timezone , timedelta
import re
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
   
    await startup_db_client(app)
    yield

    await shutdown_db_client(app)



async def shutdown_db_client(app):
    app.mongodb_client.close()
    print("Database disconnected.")

async def startup_db_client(app):
    app.mongodb_client = AsyncIOMotorClient(
        os.getenv("MONGODB_URI")
    )

    await app.mongodb_client.admin.command("ping")

    app.mongodb = app.mongodb_client["nish"]

    print("MongoDB connected successfully!")
app = FastAPI(lifespan=lifespan)


origins = [
    
    
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/")
def main():
    return {"status":"running"}


@app.get("/health")
def health_check():
    return {"health":"okok"}

@app.post("/api/v1/token", response_model=models.token)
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


@app.get("/api/v1/me", response_model=models.UsersPublic)
async def display_me(token: Annotated[str, Depends(oauth2_scheme)], request : Request):
    user_id = verify_access_token(token)
    if user_id is None:
        raise HTTPException(status_code=401, detail= "unauthorized")
    result = await request.app.mongodb["Users"].find_one({"_id":ObjectId(user_id)})
    if result is None:
        raise HTTPException(status_code=404, detail="user not found")
    return result


app.include_router(userhandeler.router)
app.include_router(clienthandeler.router)
app.include_router(foodhandeler.router)
app.include_router(mehandeler.router)
app.include_router(deithandeler.router)