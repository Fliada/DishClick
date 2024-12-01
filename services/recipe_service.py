import base64
import json
from logging import Logger
from typing import Set, List
from collections import defaultdict
import aiohttp
from sqlalchemy.orm import aliased
import config
from models.ingredient import Ingredient
from models.recipe import Recipe

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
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
    def __init__(self, session_factory, recipe_table, link_new_table, recipe_ingredients_table, ingredient_table):
        self.session_factory = session_factory
        self.recipe_table = recipe_table
        self.link_new_table = link_new_table
        self.recipe_ingredients_table = recipe_ingredients_table
        self.ingredient_table = ingredient_table

    async def get_recipe_photo_by_name(self, name_dish: str):
        async with self.session_factory() as session:
            query = (
                select(self.recipe_table.c.name_dish, self.link_new_table.c.photo)
                .join(self.link_new_table, self.recipe_table.c.id == self.link_new_table.c.id)
                .where(self.recipe_table.c.name_dish == name_dish)
            )
            result = await session.execute(query)
            return result.fetchone()

    async def get_random_recipes(self, limit: int):
        async with self.session_factory() as session:
            # Использование оператора || для объединения строк в SQLite
            query = (
                select(
                    self.recipe_table.c.name_dish,
                    self.recipe_table.c.manual,
                    self.link_new_table.c.photo,
                    func.group_concat(
                        self.ingredient_table.c.name_ingr
                        + ' (' + self.recipe_ingredients_table.c.count + ')',
                        ', '
                    ).label('ingredients')
                )
                .join(self.link_new_table, self.recipe_table.c.id == self.link_new_table.c.id)
                .join(self.recipe_ingredients_table,
                      self.recipe_table.c.id == self.recipe_ingredients_table.c.recipe_id)
                .join(self.ingredient_table, self.recipe_ingredients_table.c.ingr_id == self.ingredient_table.c.id)
                .where(self.link_new_table.c.photo.like("%eda.ru%"))
                .group_by(self.recipe_table.c.id, self.recipe_table.c.name_dish, self.recipe_table.c.manual,
                          self.link_new_table.c.photo)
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
                    {"ingredient": ingredient.split(" (")[0], "count": ingredient.split(" (")[1][:-1]}
                    for ingredient in ingredients.split(", ")
                ]

            # Формируем список рецептов с ингредиентами
            return [
                {
                    "name_dish": recipe_data['name_dish'],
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
    def format_ingredient(count: str, ingredient: str) -> str:
        """
        Форматирует ингредиент в строку вида "мука 200 г".
        """
        return f"{ingredient} {count}"
