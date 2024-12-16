from pydantic import BaseModel


class IngredientResponse(BaseModel):
    name: str
    count: str