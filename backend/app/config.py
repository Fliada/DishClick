from enum import Enum
from os import getenv
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

REDIS_URL = getenv("REDIS_URL")
RABBIT_URL = getenv("RABBIT_URL")


MINIO_HOST = os.getenv("MINIO_HOST", "minio:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin")
BUCKET_NAME = "uploads"

prompts_path = Path("/backend/app/prompts/generate")
formatting_prompts_path = prompts_path.parent / "formatting.txt"
translating_prompts_path = prompts_path.parent / "translating.txt"


class PROMPTS_PATH(Enum):
    NAME = prompts_path / "dish_by_name.txt"
    INGREDIENTS = prompts_path / "dish_by_ingredients.txt"
    PHOTO = prompts_path / "dish_by_photo.txt"
