from typing import List, Optional
from datetime import datetime, timezone, date
from typing import Literal
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
from bson import ObjectId
from typing import Annotated, Literal, TypeAlias
from datetime import datetime
from pydantic import BaseModel, Field, BeforeValidator
from .foodmodels import *

PyObjectId: TypeAlias = Annotated[str, BeforeValidator(str)]

class Day(BaseModel):
    day_name : str
    day_date : date
    Early_morning : List[food]  | None = None
    Breakfast : List[food] | None = None
    Mid_meal: List[food] | None = None
    Lunch: List[food] | None = None
    Evening_tea: List[food] | None = None
    Evening_snacks: List[food] | None = None
    Dinner: List[food] | None = None
    Post_dinner: List[food] | None = None
    Pre_workout : List[food] | None = None
    Post_workout: List[food] | None = None

class Diet_table(BaseModel):
    id: PyObjectId = Field(alias="_id")
    client_id : PyObjectId
    diet_list : List[Day]
    created_at: datetime

class Diet_tableCreate(BaseModel):
    client_id : PyObjectId
    diet_list : List[Day]
   
class Diet_tableUpdate(BaseModel):
 
    diet_list : List[Day] | None =  None


