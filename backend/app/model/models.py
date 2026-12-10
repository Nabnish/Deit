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
    password: str
    role: Literal["admin","client"]
    CreatedAt : datetime

class specs(BaseModel):
    allergy: str
    likes: str
    dislikes: str
    preference : Literal["Non-Veg","Veg","Ovo-Veg","Vegan"]

class medical(BaseModel):
    history: str
    medicines: str
    diagnosis: str
    suppliments: str

class weight(BaseModel):
    start: float
    current: float

class body(BaseModel):
    arms: float
    shoulderS: float
    waist: float
    hips: float
    thighs: float



class Client(BaseModel):
    id: str
    name: str
    age: str
    weight_records: weight

    plan: str
    duration: date
    height: float
    deit_preference: specs
    activity: str
    measurements: body

    CreatedAt : datetime


class  food(BaseModel):
    id: str
    title: str
    quantity: int
    ingredients: list[str]
    recipe: str
    
