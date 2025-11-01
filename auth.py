from fastapi import HTTPException
from jose import JWTError, jwt
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os
from passlib.context import CryptContext

load_dotenv()

password_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


if not os.getenv('SECRET_KEY'):
    raise Exception('secret key auth error!')

SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = 'HS256'
TOKEN_DURATION_DAYS = 365


async def create_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=TOKEN_DURATION_DAYS)
    to_encode.update({'exp': expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


async def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail='not authorized'
)


async def hash_password(password: str) -> str:
    return password_context.hash(password)


async def verify_password(password_of_user: str, hashed_password: str) -> bool:
    return password_context.verify(password_of_user, hashed_password)