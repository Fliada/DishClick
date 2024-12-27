import logging 
from openai import OpenAI

import config


client = OpenAI(api_key=config.OPENAI_API_KEY)
logger = logging.Logger(__name__)

async def fetch_recipe_by_name(prompt: str) -> str:
    """Отправляет запрос в ChatGPT для получения рецепта по названию."""
    try:
        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
        )
        logger.warning("Success fetching recipe by name")
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error fetching recipe by name: {e}")
        raise
    # return "success"
    
async def fetch_recipe_by_ingridients(prompt: str) -> str:
    """Отправляет запрос в ChatGPT для получения рецепта по ингредиентам."""
    try:
        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
        )
        logger.warning("Success fetching recipes by ingredients")
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error fetching recipes by ingredients: {e}")
        raise
    # return "success"

async def fetch_recipe_by_photo(prompt: str, encoded_image: str = None) -> str:
    """Отправляет запрос в ChatGPT для получения рецепта по фото."""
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
        logger.warning(f"Success fetching recipe")
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error fetching recipe: {e}")
        raise
    # return "success"