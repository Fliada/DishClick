from pydantic import BaseModel


class Calories(BaseModel):
    total: int
    proteins: int
    fats: int
    carbohydrates: int