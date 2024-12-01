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


async def fetch_recipe(prompt: str) -> str:
    pass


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
            max_tokens=300,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error fetching recipe: {e}")
        raise


def parse_recipe_response(response: str) -> Recipe:
    """Парсит JSON или текстовый ответ в объект Recipe."""
    try:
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
    except json.JSONDecodeError:
        # Если ответ в текстовом формате
        lines = response.split("\n")
        dish_name = lines[0].strip() if lines else "Неизвестное блюдо"
        ingredients = [
            Ingredient(name=line.strip(), count=None)
            for line in lines
            if "–" in line or "-" in line
        ]
        recipe_steps = [step.strip() for step in lines if step.startswith("1.")]

        return Recipe(
            dishName=dish_name,
            cook_time="",
            ingredients=ingredients,
            recipe=recipe_steps,
        )
