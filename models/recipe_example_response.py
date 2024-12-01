from typing import List
from pydantic import BaseModel

from models.ingredients_response import IngredientResponse


class RecipeResponse(BaseModel):
    name_dish: str
    recipe: List[str]
    ingredients: List[IngredientResponse]
    photo: str
