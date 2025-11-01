from fastapi import FastAPI
from db import init_db
import asyncio
from routers import router
from fastapi.middleware.cors import CORSMiddleware
 
async def main():
    await init_db()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins= 'http://localhost:5173',          
    allow_credentials=True,
    allow_methods=["*"],             
    allow_headers=["*"],             
)
app.include_router(router)


if __name__ == '__main__':
    asyncio.run(main())
