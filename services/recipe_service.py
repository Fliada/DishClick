import base64
import json
from logging import Logger
from typing import Set

import aiohttp

import config
from models.ingredient import Ingredient
from models.recipe import Recipe

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy.orm import sessionmaker

logger = Logger(__name__)


async def process_photo(file):
    """Обрабатывает изображение и извлекает рецепт блюда через Ollama.

    Args:
        file (str): Путь к изображению блюда.

    Returns:
        Recipe: Объект рецепта.
    """

    encoded_photo = base64.b64encode(file).decode("utf-8")

    with open(config.PROMPTS_PATH.PHOTO.value, "r", encoding="utf-8") as f:
        prompt = f.read()

    response_text = await fetch_recipe_by_photo(prompt, encoded_photo)

    with open(config.translating_prompts_path, "r", encoding="utf-8") as f:
        translating_prompt_template = f.read()
    translating_prompt = translating_prompt_template.format(recipe=response_text)
    translated_recipe = await fetch_recipe(translating_prompt)

    with open(config.formatting_prompts_path, "r", encoding="utf-8") as f:
        formatting_prompt_template = f.read()
    formatting_prompt = formatting_prompt_template.format(recipe=translated_recipe)
    formatted_recipe = await fetch_recipe(formatting_prompt)

    return parse_recipe_response(formatted_recipe)


async def get_recipe_by_name(dish_name: str) -> Recipe:
    """Получить рецепт по названию блюда с форматированием.

    Args:
        dish_name (str): Название блюда.

    Returns:
        Recipe: Форматированный рецепт.
    """
    with open(config.PROMPTS_PATH.NAME.value, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    prompt = prompt_template.format(dish_name=dish_name)
    recipe_text = await fetch_recipe(prompt)

    with open(config.formatting_prompts_path, "r", encoding="utf-8") as f:
        formatting_prompt_template = f.read()

    formatting_prompt = formatting_prompt_template.format(recipe=recipe_text)

    for i in range(2):
        formatted_recipe = await fetch_recipe(formatting_prompt)
        if formatted_recipe is not None:
            break

    return parse_recipe_response(formatted_recipe)


async def find_recipes_by_ingredients(ingredients: Set[str]) -> list[Recipe]:
    """Поиск рецептов по заданным ингредиентам через Ollama.

    Args:
        ingredients (Set[str]): Перечень ингредиентов для поиска.

    Returns:
        list[Recipe]: Список найденных рецептов.
    """
    prompt_template = config.PROMPTS_PATH.INGREDIENTS.value
    matched_recipes = []

    with open(config.PROMPTS_PATH.INGREDIENTS.value, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    prompt = prompt_template.format(ingredients=", ".join(ingredients))

    response_text = await fetch_recipe(prompt)
    recipes_data = response_text.split("\n")

    for recipe_data in recipes_data:
        recipe = parse_recipe_response(recipe_data)
        if recipe:
            matched_recipes.append(recipe)

    return matched_recipes


async def fetch_recipe(prompt: str) -> str:
    """Отправляет запрос на Ollama для получения текста рецепта.

    Args:
        prompt (str): Сгенерированный текст запроса.

    Returns:
        str: Ответ от Ollama из ключа response.
    """
    async with aiohttp.ClientSession() as session:
        async with session.post(
                config.OLLAMA_URL,
                json={"model": config.MODEL_LLAMA, "prompt": prompt, "stream": False},
        ) as response:
            result = await response.json()
            return result["response"]


async def fetch_recipe_by_photo(prompt: str, photo: str) -> str:
    """Отправляет запрос на Ollama для получения текста рецепта.

    Args:
        prompt (str): Сгенерированный текст запроса.

    Returns:
        str: Ответ от Ollama из ключа response.
    """
    async with aiohttp.ClientSession() as session:
        async with session.post(
                config.OLLAMA_URL,
                json={
                    "model": config.MODEL_LLAVA,
                    "prompt": prompt,
                    "stream": False,
                    "images": [photo],
                },
        ) as response:
            result = await response.json()
            logger.fatal(result)
            return result["response"]


def parse_recipe_response(response: str) -> Recipe:
    """Парсит JSON-ответ в объект Recipe.

    Args:
        response (str): Форматированный JSON-ответ.

    Returns:
        Recipe: Объект рецепта.
    """
    try:
        logger.info(f"Форматированный запрос модели: {response}")
        response_data = json.loads(response)
        ingredients = [
            Ingredient(name=item["name"], count=item["count"])
            for item in response_data["ingredients"]
        ]
        return Recipe(
            dishName=response_data["dishName"],
            cook_time=response_data["cook_time"],
            ingredients=ingredients,
            recipe=response_data["recipe"],
        )
    except Exception as e:
        logger.error(f"Произошла ошибка: {e}\nТекущий запрос: {response}")


class RecipeService:
    def __init__(self, session_factory: sessionmaker, recipe_table: Table, link_new_table: Table):
        self.session_factory = session_factory
        self.recipe_table = recipe_table
        self.link_new_table = link_new_table

    async def get_recipe_photo_by_name(self, name_dish: str):
        async with self.session_factory() as session:
            query = (
                select(self.recipe_table.c.name_dish, self.link_new_table.c.photo)
                .join(self.link_new_table, self.recipe_table.c.id == self.link_new_table.c.id)
                .where(self.recipe_table.c.name_dish == name_dish)
            )
            result = await session.execute(query)
            return result.fetchone()