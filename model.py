from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Float, Column, Numeric, ForeignKey, Integer, CheckConstraint
from sqlalchemy.ext.asyncio import AsyncAttrs
from enum import Enum
from sqlalchemy import Enum as SQLEnum
from sqlalchemy import JSON as SQLJson



class Group(str, Enum):
    ADMIN = 'admin'
    USER = 'user'


class Base(AsyncAttrs, DeclarativeBase):
    pass


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    nickname: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String(200), nullable=False)
    group: Mapped[Group] = mapped_column(SQLEnum(Group), nullable=False, default='user')
    products: Mapped[list['Product']] = relationship(
        back_populates='user', cascade='all, delete-orphan'
    )


class Product(Base):
    __tablename__ = 'products'

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=True)
    price = Column(Numeric(10, 2), CheckConstraint('price >= 0'), nullable=False)
    photos: Mapped[list[str]] = mapped_column(SQLJson, nullable=True, default=None)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    user: Mapped['User'] = relationship(back_populates='products')
    contact: Mapped[str] = mapped_column(String(100), nullable=False)