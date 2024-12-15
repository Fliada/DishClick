from pydantic import BaseModel


class IngredientResponse(BaseModel):
    ingredient: str
    count: str