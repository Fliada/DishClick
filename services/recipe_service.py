from models.ingredient import Ingredient
from models.recipe import Recipe
from models.calories import Calories
from typing import Union, Set, List


async def process_photo(file):
    # Здесь логика обработки изображения и извлечение рецепта
    # Добавить вызов модели для обработки фото
    recipe = recipes_db.get("Борщ")
    if recipe:
        return {"recipe": recipe}



async def get_recipe_by_name(dish_name: str) -> Union[dict, None]:
    recipe = recipes_db.get(dish_name)
    if recipe:
        return {"recipe": recipe}
    return {"error": "Рецепт не найден"}



def find_recipes_by_ingredients(ingredients: Set[str]) -> List[Recipe]:
    """Функция для поиска рецептов, содержащих хотя бы один из заданных ингредиентов."""
    matched_recipes = []
    for recipe in recipes_db.values():
        recipe_ingredients = {ingredient.name for ingredient in recipe.ingredients}
        if ingredients & recipe_ingredients:  # Проверка на пересечение
            matched_recipes.append(recipe)
    return matched_recipes


recipes_db = {
    "Борщ": Recipe(
        dishName="Борщ",
        cook_time="1 час",
        ingredients=[
            Ingredient(name="Свекла", count="3 шт."),
            Ingredient(name="Морковь", count="2 шт."),
        ],
        recipe=[
            "1. Нарежьте свеклу и морковь.",
            "2. Варите овощи в воде.",
            "3. Добавьте специи и готовьте до готовности."
        ],
    ),
    "Плов": Recipe(
        dishName="Плов",
        cook_time="1.5 часа",
        ingredients=[
            Ingredient(name="Рис", count="200 г"),
            Ingredient(name="Мясо", count="300 г"),
        ],
        recipe=[
            "1. Обжарьте мясо.",
            "2. Добавьте рис и специи.",
            "3. Варите до готовности, добавляя воду по мере необходимости."
        ],
    )
}
