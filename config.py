from os import getenv
from pathlib import Path
from enum import Enum

OLLAMA_URL=getenv("OLLAMA_URL")
MODEL_LLAMA=getenv("MODEL_LLAMA")
MODEL_LLAVA=getenv("MODEL_LLAVA")

prompts_path = Path("prompts/generate")
formatting_prompts_path = prompts_path.parent / "formatting.txt"
translating_prompts_path = prompts_path.parent / "translating.txt"


class PROMPTS_PATH(Enum):
    NAME=prompts_path / "dish_by_name.txt"
    INGREDIENTS=prompts_path / "dish_by_ingredients.txt"
    PHOTO=prompts_path / "dish_by_photo.txt"
    