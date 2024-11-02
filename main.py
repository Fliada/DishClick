from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import recipe
from models.histoty_record import HistoryRecord
from models.ingredient import Ingredient
from models.recipe import Recipe
from models.calories import Calories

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
recipes_db = {
    "Борщ": Recipe(
        dishName="Борщ",
        calories=Calories(total=200, proteins=5, fats=3, carbohydrates=30),
        cook_time="1 час",
        ingredients=[
            Ingredient(name="Свекла", count="3 шт."),
            Ingredient(name="Морковь", count="2 шт.")
        ],
        recipe="Варите овощи в воде, добавляйте специи и готовьте до готовности.",
        manual="Способ приготовления: обжарьте овощи перед варкой."
    )
}

history_db = [
    HistoryRecord(id=1, timestamp="2024-10-01T12:00:00Z", query="Борщ"),
    HistoryRecord(id=2, timestamp="2024-10-02T12:00:00Z", query="Пельмени")
]