import aio_pika
import aioredis
import asyncio
import json
import logging 
# from openai import OpenAI
from PIL import Image

import config

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s', datefmt='%H:%M:%S')
logger = logging.Logger(__name__)
client = OpenAI(api_key=config.OPENAI_API_KEY)
redis = aioredis.from_url(config.REDIS_URL)
rabbit = config.RABBIT_URL
logger.warning(rabbit)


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
    
    
async def save_response_to_redis(key, response):
    """Сохраняет ответ модели в кжш по ключу."""
    await redis.set(key, response)
    logger.warning(f"Response saved to Redis: {response}")
    
    
async def on_message(message: aio_pika.IncomingMessage, channel: aio_pika.Channel):
    """Обрабатывает входящие сообщения из очереди."""
    async with message.process():
        data = json.loads(message.body)  # Получаем данные из сообщения
        request_type = data.get("request_type")
        prompt = data.get("prompt")
        image = data.get("encoded_image")
        
        print(f"Received request type {request_type}: {prompt}")
        
        response = None
        if request_type == "by_name":
            response = await fetch_recipe_by_name(prompt)
        elif request_type == "by_ingridients":
            response = await fetch_recipe_by_ingridients(prompt)
        elif request_type == "by_photo":
            response = await fetch_recipe_by_photo(prompt, image)
            prompt = image
        else:
            logger.error("Unknown request type")


        key = f"{request_type}:{prompt}"
        
        await save_response_to_redis(key, response)
        logger.warning("Successfully saved in cache, key=" + key)
        logger.warning("response=" + response)
        
async def main():
    connection = await aio_pika.connect_robust(rabbit)
    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue('llm_requests', durable=True)  
        logger.warning("Waiting for messages in 'llm_requests'...")

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                await on_message(message, channel)  

if __name__ == "__main__":
    logger.info("Model service started")
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
