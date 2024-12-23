from fastapi import APIRouter, File, UploadFile, Depends, HTTPException, Query
# from core.db import async_session_factory, recipe, link_new, recipe_ingredients, ingredient
from models.recipe_photo_response import RecipePhotoResponse
from models.recipe_example_response import RecipeResponse
from models.by_ingredients_Dto import by_ingredients_Dto
from models.by_name_Dto import by_name_Dto
from services.recipe_service import (
    process_photo,
    get_recipe_by_name,
    find_recipes_by_ingredients,
)
from services.recipe_service import RecipeService
from typing import List
# recipe_service = RecipeService(async_session_factory, recipe, link_new,recipe_ingredients, ingredient)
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


@router.get("/recipe/photo/{name_dish}", response_model=RecipePhotoResponse, summary="Получение ссылки на изображение введенного блюда")
async def get_recipe_photo(name_dish: str, service: RecipeService = Depends(lambda: recipe_service)):
    result = await service.get_recipe_photo_by_name(name_dish)
    if result is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return {"name_dish": result[0], "photo": result[1]}


# @router.get("/random", response_model=List[RecipeResponse], summary="Получение случайных рецептов в качестве примеров")
# async def get_random_recipes(
#         limit: int = Query(5, ge=1, le=50),
#         service: RecipeService = Depends(lambda: recipe_service)
# ):
#     recipes = await service.get_random_recipes(limit)
#     if not recipes:
#         raise HTTPException(status_code=404, detail="No recipes found")

#     return recipes
