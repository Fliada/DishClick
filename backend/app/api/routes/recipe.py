from models.by_name_Dto import by_name_Dto
from fastapi import APIRouter, File, UploadFile
from models.by_ingredients_Dto import by_ingredients_Dto
from services.recipe_service import (find_recipes_by_ingredients,
                                     get_recipe_by_name, process_photo)

router = APIRouter()


@router.post("/recipe_by_name")
async def get_recipe_by_name_route( request: by_name_Dto): 
    dish_name = request.dish_name
    comment = request.comment
    servings = request.servings

    result = await get_recipe_by_name(dish_name, comment, servings)
    return result


@router.post("/recipe_by_photo")
async def get_recipe_by_photo(file: UploadFile = File(...)):
    # Вызов сервиса для обработки фото
    file_bytes = await file.read()

    result = await process_photo(file_bytes)
    return result


@router.post("/recipe_by_ingredients")
async def get_recipes_by_ingredients(request: by_ingredients_Dto):
    ingredients_set = set(request.ingredients)
    comment = request.comment
    servings = request.servings

    matched_recipes = await find_recipes_by_ingredients(
        ingredients_set, comment, servings
    )
    return matched_recipes
