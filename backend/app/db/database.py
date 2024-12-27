from dotenv import load_dotenv
from sqlalchemy import create_engine, MetaData, ForeignKey, UniqueConstraint, Table, Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, class_mapper
from os import getenv


load_dotenv()
DATABASE_URL = getenv("DATABASE_URL")

# Создаем движок и метаданные
engine = create_async_engine(DATABASE_URL, echo=True)
async_session_factory = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
metadata = MetaData()
Base = declarative_base()

class BaseModel(Base):
    __abstract__ = True

    def to_dict(self):
        """
        Преобразует SQLAlchemy-модель в словарь.
        """
        return {
            column.key: getattr(self, column.key)
            for column in class_mapper(self.__class__).columns
        }

