from fastapi import APIRouter, File, UploadFile, Depends, HTTPException

from core.db import async_session_factory, recipe, link_new
from models.by_ingredients_Dto import by_ingredients_Dto
from models.recipe_photo_response import RecipePhotoResponse
from services.recipe_service import (
    process_photo,
    get_recipe_by_name,
    find_recipes_by_ingredients,
)
from services.recipe_service import RecipeService
router = APIRouter()

# Нужен роут, который будет принимать фото в .png .jpg и возвращать список ингридиентов.

recipe_service = RecipeService(async_session_factory, recipe, link_new)
# Нужен роут, который принимает список строк (ингридиенты)


router = APIRouter()


@router.get("/recipe_by_name")
async def get_recipe_by_name_route(dish_name: str):
    # Вызов сервиса для поиска по названию блюда
    result = await get_recipe_by_name(dish_name)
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
    matched_recipes = find_recipes_by_ingredients(ingredients_set)
    return matched_recipes


@router.get("/recipe/photo/{name_dish}", response_model=RecipePhotoResponse)
async def get_recipe_photo(name_dish: str, service: RecipeService = Depends(lambda: recipe_service)):
    result = await service.get_recipe_photo_by_name(name_dish)
    if result is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return {"name_dish": result[0], "photo": result[1]}