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
