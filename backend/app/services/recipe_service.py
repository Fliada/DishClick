import base64
import io
import json
from logging import Logger
from typing import Set, List
from collections import defaultdict

import asyncio
from PIL import Image
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy import Table
from sqlalchemy.orm import sessionmaker

import config
from models.ingredient import Ingredient
from models.recipe import Recipe
from .queue_cache_service import send_message, fetch_recipe_from_cache

logger = Logger(__name__)


def encode_image(image_data: bytes) -> str:
    """Кодирует изображение в base64."""
    return base64.b64encode(image_data).decode("utf-8")


def resize_image(image_data: bytes, max_size: int = 500) -> bytes:
    """Изменяет размер изображения."""
    image = Image.open(io.BytesIO(image_data))
    image.thumbnail((max_size, max_size))
    byte_array = io.BytesIO()
    image.save(byte_array, format="JPEG", quality=95)
    return byte_array.getvalue()


async def process_photo(file: bytes, filepath: str) -> Recipe:
    """Обрабатывает изображение и извлекает рецепт."""
    _request_type = "by_photo"
    resized_image = resize_image(file)
    encoded_photo = encode_image(resized_image)

    with open(config.PROMPTS_PATH.PHOTO.value, "r", encoding="utf-8") as f:
        prompt = f.read()

    response_text = await fetch_recipe_from_cache(_request_type, encoded_photo)
    if not response_text:
        await send_message(_request_type, prompt, encoded_photo)
        await asyncio.sleep(5)
        response_text = await fetch_recipe_from_cache(_request_type, encoded_photo)

    try:
        return parse_recipe_response(response_text)
    except:
        return None


async def get_recipe_by_name(
    dish_name: str, comment: str = "", servings: int = 1, filepath = None
) -> Recipe:
    """Получить рецепт по названию блюда с форматированием.

    Args:
        dish_name (str): Название блюда.

    Returns:
        Recipe: Форматированный рецепт.
    """
    _request_type = "by_name"
    with open(config.PROMPTS_PATH.NAME.value, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    prompt = prompt_template.format(
        dish_name=dish_name, comment=comment, servings=servings
    )

    
    recipe_text = await fetch_recipe_from_cache(_request_type, prompt)
    if not recipe_text:
        await send_message(_request_type, prompt)
        await asyncio.sleep(5)
        recipe_text = await fetch_recipe_from_cache(_request_type, prompt)
    
    try:
        return parse_recipe_response(recipe_text)
    except: 
        return None




async def find_recipes_by_ingredients(
    ingredients: Set[str], comment: str = "", servings: int = 1, filepath = None
) -> Recipe:
    """Поиск рецептов на основе списка ингредиентов, комментариев и количества персон.

    Args:
        ingredients (Set[str]): Список доступных ингредиентов.
        comment (str): Комментарий от пользователя.
        servings (int): Количество персон.

    Returns:
        Recipe: Рецепт блюда в формате JSON.
    """
    _request_type = "by_ingridients"
    with open(config.PROMPTS_PATH.INGREDIENTS.value, "r", encoding="utf-8") as f:
        prompt_template = f.read()
    ingredients_list = ", ".join(ingredients)
    prompt = prompt_template.format(
        ingredients_list=ingredients_list, comment=comment, servings=servings
    )

    
    recipe_text = await fetch_recipe_from_cache(_request_type, prompt)
    if not recipe_text:
        await send_message(_request_type, prompt)
        await asyncio.sleep(5)
        recipe_text = await fetch_recipe_from_cache(_request_type, prompt)

    print(f"Dish name: {ingredients}")
    print(f"Comment: {comment}")
    print(f"Servings: {servings}")
    print(f"Final prompt: {prompt}")
    
    try:
        return parse_recipe_response(recipe_text)
    except:
        return None




def parse_recipe_response(response: str, filepath: str) -> Recipe:
    """Парсит JSON или текстовый ответ в объект Recipe."""
    response_data = json.loads(response)
    ingredients = [
        Ingredient(name=item["name"], count=item.get("count"))
        for item in response_data["ingredients"]
    ]

    return Recipe(
        dishName=response_data["dishName"],
        imageUrl=filepath,
        cook_time=response_data.get("cook_time", ""),
        ingredients=ingredients,
        recipe=response_data["recipe"],
    )



class RecipeService:
    def __init__(self, session_factory, recipe_table, link_new_table, recipe_ingredients_table, ingredient_table):
        self.session_factory = session_factory
        self.recipe_table = recipe_table
        self.link_new_table = link_new_table
        self.recipe_ingredients_table = recipe_ingredients_table
        self.ingredient_table = ingredient_table

    async def get_recipe_photo_by_name(self, name_dish: str):
        async with self.session_factory() as session:
            query = (
                select(self.recipe_table.name_dish, self.link_new_table.photo)
                .join(self.link_new_table, self.recipe_table.id == self.link_new_table.id)
                .where(self.recipe_table.name_dish == name_dish)
            )
            result = await session.execute(query)
            return result.fetchone()

    async def get_random_recipes_dummy(self, limit: int):
        async with self.session_factory() as session:
            query = (
                select(self.recipe_table)
                    .order_by(func.random())
                    .limit(limit)
                )
            result = await session.execute(query)
            recipes_data = result.scalars().all()
        return str(recipes_data)
    
    async def get_random_recipes(self, limit: int):
        async with self.session_factory() as session:
            query = (
                select(
                    self.recipe_table.name_dish,
                    self.recipe_table.manual,
                    self.link_new_table.photo,
                    func.string_agg(
                        self.ingredient_table.name_ingr
                        + ' (' + self.recipe_ingredients_table.count + ')',
                        ', '
                    ).label('ingredients')
                )
                .join(self.link_new_table, self.recipe_table.id == self.link_new_table.id)
                .join(self.recipe_ingredients_table,
                      self.recipe_table.id == self.recipe_ingredients_table.recipe_id)
                .join(self.ingredient_table, self.recipe_ingredients_table.ingr_id == self.ingredient_table.id)
                # .where(self.link_new_table.photo.like("%eda.ru%"))
                .group_by(self.recipe_table.id, self.recipe_table.name_dish, self.recipe_table.manual,
                          self.link_new_table.photo)
                .order_by(func.random())
                .limit(limit)
            )

            # Выполнение запроса
            result = await session.execute(query)
            recipes_data = result.fetchall()

            # Группируем ингредиенты по рецепту
            grouped_recipes = defaultdict(lambda: {'ingredients': []})
            for recipe in recipes_data:
                recipe_name = recipe[0]
                manual = recipe[1]
                photo = recipe[2]
                ingredients = recipe[3]

                # Группируем данные по имени рецепта
                grouped_recipes[recipe_name]['name_dish'] = recipe_name
                grouped_recipes[recipe_name]['recipe'] = self.format_manual(manual)
                grouped_recipes[recipe_name]['photo'] = photo
                # Разделяем ингредиенты и их количество
                grouped_recipes[recipe_name]['ingredients'] = [
                    {"name": ingredient.split(" (")[0], "count": ingredient.split(" (")[1][:-1]}
                    for ingredient in ingredients.split(", ")
                ]

            # Формируем список рецептов с ингредиентами
            return [
                {
                    "dishName": recipe_data['name_dish'],
                    "recipe": recipe_data['recipe'],
                    "photo": recipe_data['photo'],
                    "ingredients": recipe_data['ingredients']
                }
                for recipe_data in grouped_recipes.values()
            ]

    @staticmethod
    def format_manual(manual: str) -> List[str]:
        """
        Форматирует текст рецепта в список шагов.
        """
        steps = [step.strip() for step in manual.split("\n") if step.strip()]
        return [f"{i + 1}. {step}" for i, step in enumerate(steps)]

    @staticmethod
    def format_ingredient(count: str, name: str) -> str:
        """
        Форматирует ингредиент в строку вида "мука 200 г".
        """
        return f"{name} {count}"