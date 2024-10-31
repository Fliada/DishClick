from models.ingredient import Ingredient
from models.recipe import Recipe
from models.calories import Calories
from typing import Union

async def process_photo(file):
    # Здесь логика обработки изображения и извлечение рецепта
    # Добавить вызов модели для обработки фото
    return {"recipe": "Ингредиенты и рецепт на основе фото"}


async def get_recipe_by_name(dish_name: str) -> Union[dict, None]:
    recipe = recipes_db.get(dish_name)
    if recipe:
        return {"recipe": recipe}
    return {"error": "Рецепт не найден"}

recipes_db = {
    "Борщ": Recipe(
        dishName="Борщ",
        calories=Calories(total=200, proteins=5, fats=3, carbohydrates=30),
        cook_time="1 час",
        ingredients=[
            Ingredient(name="Свекла", count="3 шт."),
            Ingredient(name="Морковь", count="2 шт."),
        ],
        recipe="Варите овощи в воде, добавляйте специи и готовьте до готовности.",
        manual="Способ приготовления: обжарьте овощи перед варкой."
    ),
    "Плов": Recipe(
        dishName="Плов",
        calories=Calories(total=250, proteins=10, fats=15, carbohydrates=20),
        cook_time="1.5 часа",
        ingredients=[
            Ingredient(name="Рис", count="200 г"),
            Ingredient(name="Мясо", count="300 г"),
        ],
        recipe="Обжарьте мясо, добавьте рис и специи, варите до готовности.",
        manual="Способ приготовления: добавляйте воду по мере впитывания."
    )
}