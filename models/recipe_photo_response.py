from pydantic import BaseModel


class RecipePhotoResponse(BaseModel):
    name_dish: str
    photo: str
