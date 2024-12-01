from pydantic import BaseModel


class IngredientResponse(BaseModel):
    ingredient: str  # Название ингредиента
    count: str  # Количество ингредиента (например, "200 г")