import base64
import io
import json
from logging import Logger
from typing import Set, List
from collections import defaultdict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy import Table
from sqlalchemy.orm import sessionmaker

import aiohttp
import config
from models.ingredient import Ingredient
from models.recipe import Recipe
from openai import OpenAI
from PIL import Image

logger = Logger(__name__)
client = OpenAI(api_key=config.OPENAI_API_KEY)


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
    resized_image = resize_image(file)
    encoded_photo = encode_image(resized_image)

    with open(config.PROMPTS_PATH.PHOTO.value, "r", encoding="utf-8") as f:
        prompt = f.read()

    response_text = await fetch_recipe_by_photo(prompt, encoded_photo)
    return parse_recipe_response(response_text, filepath)


async def fetch_recipe_by_name(prompt: str) -> str:
    try:
        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error fetching recipe by name: {e}")
        raise


async def get_recipe_by_name(
    dish_name: str, comment: str = "", servings: int = 1, filepath = None
) -> Recipe:
    """Получить рецепт по названию блюда с форматированием.

    Args:
        dish_name (str): Название блюда.

    Returns:
        Recipe: Форматированный рецепт.
    """
    with open(config.PROMPTS_PATH.NAME.value, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    prompt = prompt_template.format(
        dish_name=dish_name, comment=comment, servings=servings
    )

    recipe_text = await fetch_recipe_by_name(prompt)

    return parse_recipe_response(recipe_text, filepath)


async def fetch_recipe_by_ingridients(prompt: str) -> str:
    """Отправляет запрос для получения рецепта по ингредиентам."""
    try:
        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error fetching recipes by ingredients: {e}")
        raise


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
    with open(config.PROMPTS_PATH.INGREDIENTS.value, "r", encoding="utf-8") as f:
        prompt_template = f.read()
    ingredients_list = ", ".join(ingredients)
    prompt = prompt_template.format(
        ingredients_list=ingredients_list, comment=comment, servings=servings
    )

    recipe_text = await fetch_recipe_by_ingridients(prompt)
    print(f"Dish name: {ingredients}")
    print(f"Comment: {comment}")
    print(f"Servings: {servings}")
    print(f"Final prompt: {prompt}")
    return parse_recipe_response(recipe_text, filepath)


async def fetch_recipe_by_photo(prompt: str, encoded_image: str = None) -> str:
    """Отправляет запрос в GPT API для получения ответа."""
    try:
        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt,
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{encoded_image}"
                            },
                        },
                    ],
                }
            ],
            max_tokens=500,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error fetching recipe: {e}")
        raise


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