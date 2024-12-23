import json
import logging

import asyncio
import aio_pika
import aioredis

import config

redis = aioredis.from_url(config.REDIS_URL)
RABBIT_URL = config.RABBIT_URL

async def send_message(request_type: str, prompt: str, encoded_image: str | None = None):
    connection = await aio_pika.connect_robust(RABBIT_URL)
    async with connection:
        channel = await connection.channel()  
        if encoded_image:
            message = {"request_type": request_type, "prompt": prompt, "encoded_image": encoded_image}  
        else:
            message = {"request_type": request_type, "prompt": prompt}  

        
        await channel.default_exchange.publish(
            aio_pika.Message(body=json.dumps(message).encode()),
            routing_key="llm_requests",  
        )
        logging.info(f"Sent request: {message}")


async def fetch_recipe_from_cache(request_type: str, prompt: str):
    key = f"{request_type}:{prompt}"
    response_text = await redis.get(key)
    return response_text
