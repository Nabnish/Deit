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

class day(BaseModel):
    id: PyObjectId = Field(alias="_id")
    day_name : str
    day_date : date
    Early_morning : food  | None = None
    Breakfast : food | None = None
    Mid_meal: food | None = None
    Lunch: food | None = None
    Evening_tea: food | None = None
    Evening_snacks: food | None = None
    Dinner: food | None = None
    Post_dinner: food | None = None
    Pre_workout : food | None = None
    Post_workout: food | None = None

class diet_table(BaseModel):
    id: PyObjectId = Field(alias="_id")
    diet_list : List[day]


