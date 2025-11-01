from typing import List
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, Form, Response, Request, Query
from fastapi.responses import JSONResponse
from auth import decode_token
from db import get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from model import Product
from schemas import ProductRead, UserCreate, ProductCreate, UserLogin, ProductUpdate
from logic import create_user, add_product, delete_product, edit_product, get_nickname_with_id, get_product, get_products, login_user, logout, user_info
from decimal import Decimal


router = APIRouter()

@router.post('/edit_product/{product_id}')
async def edit_product_router(
    request: Request,
    product_id: int,
    title: str = Form(...),
    description: str = Form(default=None),
    price: float = Form(...),
    contact: str = Form(...),
    session: AsyncSession = Depends(get_async_session),
    photos: List[UploadFile] = File(default=None),
    existing_photos: List[str] = Form(default=None)
) -> dict: 
    if photos:
        photos = [photo for photo in photos if photo.filename]
    get_user_info = await user_info(request=request)
    if not get_user_info:
        raise HTTPException(
            detail='Not authorized',
            status_code=401
        )
    user_id = get_user_info.get('user_id')
    product = ProductUpdate(
        id=product_id,
        title=title,
        description=description,
        contact=contact,
        price=Decimal(price),
        user_id=get_user_info['user_id']
)
    return await edit_product(
        product=product, 
        session=session, 
        photos=photos,
        product_id=product_id,
        user_id=user_id,
        existing_photos=existing_photos
)


@router.get('/get_nickname_with_id/{user_id}')
async def get_nickname_with_id_router(
    user_id: int,
    session: AsyncSession = Depends(get_async_session)
) -> str:
    return await get_nickname_with_id(user_id=user_id, session=session)


@router.get('/get_product/{product_id}')
async def get_product_router(
    product_id: int,
    session: AsyncSession = Depends(get_async_session)
) -> dict:
    return await get_product(product_id=product_id, session=session)


@router.get('/get_products')
async def get_products_router(
    request: Request,
    profile_id: int | None = Query(None),
    skip: int = Query(0),
    limit: int = Query(10),
    session: AsyncSession = Depends(get_async_session),
) -> list[ProductRead]:
    return await get_products(
        session=session, skip=skip, limit=limit, profile_id=profile_id, request=request
    )


@router.post('/delete_product')
async def delete_product_router(
    product_id: int,
    request: Request,
    session: AsyncSession = Depends(get_async_session)
) -> dict: 
    return await delete_product(request=request, session=session, product_id=product_id)


@router.post('/create_user')
async def create_user_router(
    user: UserCreate,
    response: Response,
    session: AsyncSession = Depends(get_async_session)
) -> JSONResponse:
    return await create_user(user=user, session=session, response=response)


@router.post('/login')
async def login_user_router(
    response: Response,
    user: UserLogin,
    session: AsyncSession = Depends(get_async_session),
) -> dict:
    return await login_user(
        user=user, session=session, response=response,
    )


@router.post('/logout')
async def logout_router(
    response: Response,
) -> dict:
    return await logout(
        response=response,
    )


@router.get('/user_info')
async def user_info_router(
    request: Request
) -> dict | None:
    return await user_info(request=request)


@router.post('/add_product')
async def add_product_router(
    request: Request,
    title: str = Form(...),
    description: str = Form(default=None),
    price: float = Form(...),
    contact: str = Form(...),
    session: AsyncSession = Depends(get_async_session),
    photos: List[UploadFile] = File(default=None),
) -> JSONResponse:
    photos = [photo for photo in photos if photo.filename]
    get_user_info = await user_info(request=request)
    if not get_user_info:
        raise HTTPException(
            detail='Not authorized',
            status_code=401
        )
    product = ProductCreate(
        title=title,
        description=description,
        contact=contact,
        price=Decimal(price),
        user_id=get_user_info['user_id']
)
    return await add_product(
        product=product, 
        session=session, 
        photos=photos
)