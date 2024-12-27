from typing import List, Optional
from pydantic import BaseModel
from models.calories import Calories
from models.ingredient import Ingredient


class Recipe(BaseModel):
    dishName: str
    imageUrl: str | None
    cook_time: str
    ingredients: List[Ingredient]
    recipe: List[str]
