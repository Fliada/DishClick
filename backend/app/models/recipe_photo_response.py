from pydantic import BaseModel


class RecipePhotoResponse(BaseModel):
    dish_name: str
    photo: str