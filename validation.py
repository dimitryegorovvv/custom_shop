from fastapi import HTTPException, UploadFile
from schemas import UserCreate
from sqlalchemy.ext.asyncio import AsyncSession
from schemas import UserCreate, UserLogin
from model import User
from fastapi import UploadFile, HTTPException
from sqlalchemy import select
from auth import verify_password

ALLOWED_TYPES = {"image/png", "image/jpeg", "image/webp"}


async def validate_file_type(photo: UploadFile) -> None:
    if photo.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f'Фото "{photo.filename}" имеет недопустимый тип файла'
        )

async def password_validation(user: UserCreate) -> None:
    if user.password != user.password_2:
        raise HTTPException(
            status_code=400,
            detail='Пароли не совпадают'
        )
    

async def nickname_validation(user: UserCreate, session: AsyncSession) -> None:
    check_exist_nickname = await session.execute(select(User).where(User.nickname == user.nickname))
    if check_exist_nickname.scalar_one_or_none():
        raise HTTPException(
            status_code=400,
            detail='Пользователь с данным никнеймом уже зарегистрирован'
        )
    

async def email_validation(user: UserCreate, session: AsyncSession) -> None:
    check_exist_email = await session.execute(select(User).where(User.email == user.email))
    if check_exist_email.scalar_one_or_none():
        raise HTTPException(
            status_code=400,
            detail='Пользователь с данным email уже зарегистрирован'
        )
    

async def validate_login_user(user: UserLogin, session: AsyncSession) -> User:
    get_user = await session.execute(
        select(User).where(User.nickname == user.nickname_or_email)
    )
    get_user = get_user.scalar_one_or_none()
    if not get_user:
        get_user = await session.execute(
            select(User).where(User.email == user.nickname_or_email)
        )
        get_user = get_user.scalar_one_or_none()
        if not get_user:
            raise HTTPException(
                status_code=401,
                detail='Неверный логин или пароль'
            ) 
    if not await verify_password(user.password, get_user.password):
         raise HTTPException(
            status_code=401,
            detail='Неверный пароль'
        ) 
    return get_user