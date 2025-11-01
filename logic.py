from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from schemas import ProductUpdate, UserCreate, ProductCreate, UserLogin
from model import User, Product
import aiofiles
from fastapi import File, Request, UploadFile, HTTPException, Response, Query
from fastapi.responses import JSONResponse
from typing import List
import os
from sqlalchemy import select
from auth import hash_password, verify_password, create_token, decode_token, TOKEN_DURATION_DAYS
from validation import validate_file_type, validate_login_user, email_validation, nickname_validation, password_validation
from sqlalchemy.orm import selectinload
from sqlalchemy.orm.attributes import flag_modified



UPLOAD_DIR = 'uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)
expire = datetime.utcnow() + timedelta(days=TOKEN_DURATION_DAYS)


async def edit_product(
        product: ProductUpdate,
        session: AsyncSession,
        product_id: int,
        user_id: int,
        photos: List[UploadFile],
        existing_photos: List[str]
) -> dict:
    result = await session.execute(select(Product).where(Product.id == product_id))
    product_db = result.scalar_one_or_none()
    if not product_db:
        raise HTTPException(status_code=404, detail="Product not found")
    if user_id != product_db.user_id:
        raise HTTPException(status_code=403, detail="You cannot edit this product")
    old_photos = product_db.photos or []
    for photo in list(old_photos):
        if photo not in existing_photos:
            filepath = os.path.join(UPLOAD_DIR, photo)
            if not os.path.exists(filepath):
                print(filepath)
                raise HTTPException(status_code=500, detail="Server error, path does not exist")
            os.remove(filepath)
            old_photos.remove(photo)
    photos_list = old_photos[:]
    if photos:
        for photo in photos:
            await validate_file_type(photo=photo)
            path = os.path.join(UPLOAD_DIR, photo.filename)
            async with aiofiles.open(path, "wb") as file:
                while content := await photo.read(1024):
                    await file.write(content)
            photos_list.append(photo.filename)
    product_dict = product.dict()
    product_dict['photos'] = photos_list[:]
    for key, value in product_dict.items():
        setattr(product_db, key, value)
    flag_modified(product_db, 'photos')
    await session.commit()
    await session.refresh(product_db)
    return {"details": "Product has been edited"}


async def get_nickname_with_id(
    user_id: int,
    session: AsyncSession
) -> str:
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            detail='User not found',
            status_code=404
        ) 
    return user.nickname


async def get_product(
    product_id: int,
    session: AsyncSession
) -> dict:
    result = await session.execute(select(Product.__table__.c, User.nickname, User.id)
                                   .join(Product.user)
                                   .where(Product.id == product_id))
    product = result.mappings().first()
    if not product:
        raise HTTPException(
            detail='Product not found',
            status_code=404
        )
    return product


async def get_products(
    profile_id: int | None,
    skip: int,
    limit: int,
    session: AsyncSession,
    request: Request
) -> list[Product]:
    if not profile_id:
        result = await session.execute(select(Product).offset(skip).limit(limit))
        products = result.scalars().all()
        if not products:
            raise HTTPException(
                detail='Products not found="(',
                status_code=404
            ) 
        return products
    else:
        result = await session.execute(select(User)
            .options(selectinload(User.products))
            .where(User.id == profile_id)
        )        
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(
                detail='User not found',
                status_code=404
            ) 
        return user.products


async def delete_product(
        product_id: int,
        request: Request,
        session: AsyncSession
) -> dict:
    token = request.cookies.get('access_token')
    result_user = await decode_token(token)
    user_id = result_user.get('user_id')
    result = await session.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(
            detail='Product not found',
            status_code=404
        ) 
    if user_id != product.user_id:
        raise HTTPException(
            detail='invalid user for this product',
            status_code=400
        ) 
    await session.delete(product)
    await session.commit()
    return {'details': 'product has been deleted'}


async def user_info(
    request: Request
) -> dict | None:
    get_token = request.cookies.get('access_token') 
    if get_token:
        paylod = await decode_token(get_token)
        nickname = paylod.get('nickname')
        user_id = paylod.get('user_id')
        email = paylod.get('email')
        return ({"nickname": nickname, 'user_id': user_id, 'email': email})
    


async def login_user(
        user: UserLogin,
        session: AsyncSession,
        response: Response,
) -> dict:
    get_user = await validate_login_user(user=user, session=session)
    token = await create_token(
        {"nickname": get_user.nickname, 'email': get_user.email, 'user_id': get_user.id}
    )
    response.set_cookie(
        key='access_token',
        value=token,
        httponly=True,
        max_age=TOKEN_DURATION_DAYS * 24 * 60 * 60,
        # expires=expire.strftime("%a, %d-%b-%Y %H:%M:%S GMT"),
        expires=TOKEN_DURATION_DAYS * 24 * 60 * 60,
        samesite='none',
        secure=True
    )
    return {"message": "success auth"}


async def logout(response: Response) -> dict:
    response.delete_cookie('access_token', secure=True, samesite='none')
    return {'detal': 'logged out'}


async def create_user(
        user: UserCreate, 
        session: AsyncSession, 
        response: Response
) -> Response:
    await password_validation(user=user)
    await nickname_validation(user=user, session=session)
    await email_validation(user=user, session=session)
    user.password = await hash_password(user.password)
    new_user = User(**user.dict(exclude={'password_2'}))
    session.add(new_user)
    await session.commit()
    token = await create_token(
        {"nickname": new_user.nickname, 'email': new_user.email, 'user_id': new_user.id}
    )
    response = JSONResponse(
        content={'detail': 'user has been created'},
        status_code=201
    )
    response.set_cookie(
        key='access_token',
        value=token,
        httponly=True,
        max_age=TOKEN_DURATION_DAYS * 24 * 60 * 60,
        expires=TOKEN_DURATION_DAYS * 24 * 60 * 60,
        samesite='none',
        secure=True
    )
    return response


async def add_product(
        product: ProductCreate,
        session: AsyncSession,
        photos: List[UploadFile]
) -> JSONResponse:
    if photos:
        photos_list = []
        for photo in photos:
            await validate_file_type(photo=photo)
            path = os.path.join(UPLOAD_DIR, str(photo.filename))
            async with aiofiles.open(path, 'wb') as file:
                while content := await photo.read(1024):
                    await file.write(content)
            photos_list.append(photo.filename)
        product.photos = photos_list
    new_product = Product(**product.dict())
    session.add(new_product)
    await session.commit()
    return JSONResponse(
        content={'detail': 'product has been added'},
        status_code=201
    )


