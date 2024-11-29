from dotenv import load_dotenv
from sqlalchemy import create_engine, MetaData, ForeignKey, UniqueConstraint, Table, Column, Integer, String, Text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from os import getenv
load_dotenv()
DATABASE_URL = getenv("DATABASE_URL")

# Создаем движок и метаданные
engine = create_async_engine(DATABASE_URL, echo=True)
async_session_factory = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
metadata = MetaData()

# Подключение
connection = engine.connect()

calories = Table(
    "calories",
    metadata,
    Column("recipe_id", Integer, ForeignKey("recipe.id"), primary_key=True),
    Column("calories", String),
    Column("proteins", String),
    Column("fats", String),
    Column("carbohydrates", String),
)


category = Table(
    "category",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name_cat", String, nullable=False),
    UniqueConstraint("name_cat", name="uq_name_cat")
)

# Таблица recipe
recipe = Table(
    "recipe",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name_dish", String, nullable=False),
    Column("count_portion", String),
    Column("cook_time", String),
    Column("manual", Text),
    UniqueConstraint("name_dish", name="uq_recipe_name_dish")
)

# Таблица ingredient
ingredient = Table(
    "ingredient",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name_ingr", String, nullable=False),
    UniqueConstraint("name_ingr", name="uq_ingredient_name_ingr")
)

# Таблица recipe_ingredients
recipe_ingredients = Table(
    "recipe_ingredients",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("recipe_id", Integer, ForeignKey("recipe.id", ondelete="CASCADE"), nullable=False),
    Column("ingr_id", Integer, ForeignKey("ingredient.id", ondelete="CASCADE"), nullable=False),
    Column("count", String)
)


# Таблица recipe_categories
recipe_categories = Table(
    "recipe_categories",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("recipe_id", Integer, ForeignKey("recipe.id", ondelete="CASCADE"), nullable=False),
    Column("cat_id", Integer, ForeignKey("category.id", ondelete="CASCADE"), nullable=False)
)

# Таблица link
link = Table(
    "link",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("link", String, nullable=False),
    Column("photo", String),
    UniqueConstraint("link", name="uq_link_link")
)

# Таблица link_new
link_new = Table(
    "link_new",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("photo", String, nullable=False),
    Column("recipe_id", Integer, ForeignKey("recipe.id", ondelete="CASCADE"))
)