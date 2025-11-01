from pydantic import BaseModel, Field, EmailStr, condecimal
from model import Group
from typing import List, Optional
from decimal import Decimal


class ProductCreate(BaseModel):
    title: str = Field(..., max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price: Decimal = Field(..., multiple_of=0.01, ge=0, max_digits=10)
    photos: Optional[list[str]] = Field(None)
    user_id: int
    contact: str = Field(max_length=100)


class ProductUpdate(ProductCreate):
    id: int = Field(...)
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    photos: Optional[list[str]] = None
    contact: Optional[str] = None


    class Config:
        extra = 'forbid'
    


class ProductRead(BaseModel):
    id: int
    title: str
    description: str
    price: float
    photos: list[str] = []
    user_id: int
    contact: str

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    nickname: str = Field(..., max_length=20)
    email: EmailStr = Field(..., max_length=50)
    password: str = Field(..., max_length=30)
    password_2: str = Field(..., max_length=30)


class UserLogin(BaseModel):
    nickname_or_email: str = Field(..., max_length=50)
    password: str = Field(..., max_length=30)


class UserRead(BaseModel):
    id: int
    nickname: str 
    email: EmailStr 
    password: str
    group: Group
    nickname: str
    products: List[ProductRead] = []

    class Config:
        from_attributes = True