import base64
import io
import json
from logging import Logger
from typing import Set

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


async def process_photo(file: bytes) -> Recipe:
    """Обрабатывает изображение и извлекает рецепт."""
    resized_image = resize_image(file)
    encoded_photo = encode_image(resized_image)

    with open(config.PROMPTS_PATH.PHOTO.value, "r", encoding="utf-8") as f:
        prompt = f.read()

    response_text = await fetch_recipe_by_photo(prompt, encoded_photo)
    return parse_recipe_response(response_text)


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
    dish_name: str, comment: str = "", servings: int = 1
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

    return parse_recipe_response(recipe_text)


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
    ingredients: Set[str], comment: str = "", servings: int = 1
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
    return parse_recipe_response(recipe_text)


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


def parse_recipe_response(response: str) -> Recipe:
    """Парсит JSON или текстовый ответ в объект Recipe."""
    response_data = json.loads(response)
    ingredients = [
        Ingredient(name=item["name"], count=item.get("count"))
        for item in response_data["ingredients"]
    ]

    return Recipe(
        dishName=response_data["dishName"],
        cook_time=response_data.get("cook_time", ""),
        ingredients=ingredients,
        recipe=response_data["recipe"],
    )
