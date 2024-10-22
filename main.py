from fastapi import FastAPI
from api.routes import recipe_by_photo, recipe_by_name

app = FastAPI()

# Подключаем роуты
app.include_router(recipe_by_photo.router, prefix="/recipes")
app.include_router(recipe_by_name.router, prefix="/recipes")
