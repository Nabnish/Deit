from typing import List, Optional
from datetime import datetime, timezone, date
from typing import Literal
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
from bson import ObjectId
from typing import Annotated, Literal
from datetime import datetime
from pydantic import BaseModel, Field, BeforeValidator

PyObjectId = Annotated[str, BeforeValidator(str)]


class Users(BaseModel):
    id: PyObjectId = Field(alias="_id")
  
    username: str
    password_hash: str
    role: Literal["admin","client"]
    CreatedAt : datetime

class UsersPublic(BaseModel):
    id: PyObjectId = Field(alias="_id")
    
    username: str

    role: Literal["admin","client"]
    CreatedAt : datetime

class token(BaseModel):
    access_token : str
    token_type : str
class UsersUpdate(BaseModel):
    username:str | None = None
    password_hash : str | None = None
