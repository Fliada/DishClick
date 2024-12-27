from faker import Faker
import random
from logging import Logger

from .database import async_session_factory
from .models import Category, Ingredient, Recipe, RecipeCategories, RecipeIngredients

fake = Faker()
logger = Logger(__name__)

async def fake_data():
    logger.info("faking...")
    async with async_session_factory() as db_session:
        categories = []
        for _ in range(5):  
            category = Category(name_cat=fake.unique.word())
            categories.append(category)
        logger.info(categories)
        db_session.add_all(categories)
        await db_session.commit()
        
        ingredients = []
        for _ in range(10): 
            ingredient = Ingredient(name_ingr=fake.unique.word())
            ingredients.append(ingredient)
        
        db_session.add_all(ingredients)
        await db_session.commit()
        
        recipes = []
        for _ in range(20):  
            recipe = Recipe(
                name_dish=fake.unique.word(),
                count_portion=str(random.randint(1, 10)),
                cook_time=fake.word(),
                manual=fake.text(max_nb_chars=200)
            )
            

            # selected_categories = random.sample(categories, random.randint(1, 3))
            # for cat in selected_categories:
            #     recipe_category = RecipeCategories(recipe=recipe, category=cat)
            #     recipe.categories.append(recipe_category)

            # selected_ingredients = random.sample(ingredients, random.randint(1, 5))
            # for ing in selected_ingredients:
            #     recipe_ingredient = RecipeIngredients(recipe=recipe, ingr_id=ing.id, count=str(random.randint(1, 5)))
            #     recipe.ingredients.append(recipe_ingredient)

            recipes.append(recipe)
        
        db_session.add_all(recipes)
        await db_session.commit()