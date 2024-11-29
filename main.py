from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import recipe
from models.histoty_record import HistoryRecord
from models.ingredient import Ingredient
from models.recipe import Recipe
from models.calories import Calories
from services.recipe_service import RecipeService


app = FastAPI()




origins = [
    "http://localhost:3000",
    "http://example.com"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
# Подключаем роуты
#app.include_router(recipe.get_recipe_by_photo, prefix="/recipes")
app.include_router(recipe.router, prefix="/api/recipes")

history_db = [
    HistoryRecord(id=1, timestamp="2024-10-01T12:00:00Z", query="Борщ"),
    HistoryRecord(id=2, timestamp="2024-10-02T12:00:00Z", query="Пельмени")
]