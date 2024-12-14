from typing import List

from pydantic import BaseModel


class by_name_Dto(BaseModel):
    dish_name: str = ""
    comment: str = ""
    servings: str = "1"
