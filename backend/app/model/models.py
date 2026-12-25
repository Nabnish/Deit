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

class token(BaseModel):
    access_token : str
    token_type : str

class specs(BaseModel):
    allergy: str |  None = None
    likes: str | None =  None
    dislikes: str | None = None
    preference : Literal["Non-Veg","Veg","Ovo-Veg","Vegan"]

class medical(BaseModel):
    history: str | None =  None 
    medicines: str | None =  None
    diagnosis: str | None = None
    suppliments: str | None =  None

class weight(BaseModel):
    start: float
    current: float

class body(BaseModel):
    arms: float | None = None
    shoulderS: float | None = None
    waist: float | None = None
    hips: float |  None = None
    thighs: float |  None =  None

class Duration(BaseModel):
    start_date: date
    end_date: date

class Client(BaseModel):
    id: PyObjectId = Field(alias="_id")
    name: str
    age: int
    weight_records: weight
    medical_records : medical | None = None
    plan: str
    duration: Duration
    height: float | None = None
    deit_preference: specs
    activity: str | None = None
    measurements: body | None =  None

    CreatedAt : datetime


class ClientCreate(BaseModel):
    name: str
    age: int
    weight_records: weight
    medical_records: medical | None = None
    plan: str
    duration: Duration
    height: float | None = None
    deit_preference: specs
    activity: str | None = None
    measurements: body | None = None

class SpecsUpdate(BaseModel):
    allergy: str | None = None
    likes: str | None = None
    dislikes: str | None = None
    preference: Literal["Non-Veg", "Veg", "Ovo-Veg", "Vegan"] | None = None

class WeightUpdate(BaseModel):
    start: float | None = None
    current: float | None = None

class DurationUpdate(BaseModel):
    start_date: date | None = None
    end_date: date |  None =  None

class ClientUpdate(BaseModel):
    name: str | None = None
    age: int | None = None
    weight_records: WeightUpdate | None = None
    medical_records: medical | None = None
    plan: str | None = None
    duration: DurationUpdate | None = None
    height: float | None = None
    deit_preference: SpecsUpdate | None = None
    activity: str | None = None
    measurements: body | None = None


class  food(BaseModel):
    id: PyObjectId = Field(alias="_id")
    title: str 
    quantity: int | None = None
    ingredients: list[str] | None = None
    recipe: str | None = None
    createdAt : datetime

class FoodCreate(BaseModel):
    title: str 
    quantity: int | None = None
    ingredients: list[str] | None = None
    recipe: str | None = None
    
class FoodUpdate(BaseModel):
    title: str | None = None
    quantity: int | None = None
    ingredients: list[str] | None = None
    recipe: str | None = None
    