from typing import List
from pydantic import BaseModel


class by_ingredients_Dto(BaseModel):
    ingredients: List[str]