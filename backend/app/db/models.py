from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from .database import BaseModel


class Calories(BaseModel):  
    __tablename__ = "calories"
    id = Column(Integer, primary_key=True, index=True)
    recipe_id = Column(Integer, ForeignKey("recipe.id"))
    calories = Column(String)
    proteins = Column(String)
    fats = Column(String)
    carbohydrates = Column(String)
    
    recipe = relationship("Recipe", back_populates="calories")


class Category(BaseModel):
    __tablename__ = "category"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name_cat = Column(String, nullable=False)
    
    __table_args__ = (
        UniqueConstraint("name_cat", name="uq_name_cat"),  # Уникальное ограничение для name_cat
    )
    
    recipe_categories = relationship("RecipeCategories", back_populates="category")


class Recipe(BaseModel):
    __tablename__ = "recipe"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name_dish = Column(String, nullable=False)
    count_portion = Column(String)  # Количество порций
    cook_time = Column(String)       # Время приготовления
    manual = Column(String)            # Инструкция по приготовлению

    __table_args__ = (
        UniqueConstraint("name_dish", name="uq_recipe_name_dish"),
    )
    
    calories = relationship("Calories", back_populates="recipe")
    categories = relationship("RecipeCategories", back_populates="recipe") 
    link_new = relationship("LinkNew", back_populates="recipe") 


class Ingredient(BaseModel):
    __tablename__ = "ingredient"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name_ingr = Column(String, nullable=False)

    __table_args__ = (
        UniqueConstraint("name_ingr", name="uq_ingredient_name_ingr"),
    )


class RecipeIngredients(BaseModel):
    __tablename__ = "recipe_ingredients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer, ForeignKey("recipe.id", ondelete="CASCADE"), nullable=False)
    ingr_id = Column(Integer, ForeignKey("ingredient.id", ondelete="CASCADE"), nullable=False)
    count = Column(String)  # Количество ингредиента


class RecipeCategories(BaseModel):
    __tablename__ = "recipe_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer, ForeignKey("recipe.id", ondelete="CASCADE"), nullable=False)
    cat_id = Column(Integer, ForeignKey("category.id", ondelete="CASCADE"), nullable=False)

    recipe = relationship("Recipe", back_populates="categories") 
    category = relationship("Category", back_populates="recipe_categories") 


class Link(BaseModel):
    __tablename__ = "link"

    id = Column(Integer, primary_key=True, autoincrement=True)
    link = Column(String, nullable=False)
    photo = Column(String)

    __table_args__ = (
        UniqueConstraint("link", name="uq_link_link"),
    )


class LinkNew(BaseModel):
    __tablename__ = "link_new"

    id = Column(Integer, primary_key=True)
    photo = Column(String, nullable=False)
    recipe_id = Column(Integer, ForeignKey("recipe.id", ondelete="CASCADE"))
    
    recipe = relationship("Recipe", back_populates="link_new") 