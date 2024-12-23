from os import getenv

from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = getenv("OPENAI_API_KEY")
OPENAI_MODEL = getenv("OPENAI_MODEL")
REDIS_URL = getenv("REDIS_URL")
RABBIT_URL = getenv("RABBIT_URL")
