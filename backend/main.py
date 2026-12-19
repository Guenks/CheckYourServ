import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from auth import router as auth_router
from database import init_db
from servers import router as servers_router


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(lifespan=lifespan)
# other routes
app.include_router(auth_router)
app.include_router(servers_router)

# authorized origins
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")  # default port for Vite

# CORS (to debug with call in navigator)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/helloworld")
def hello() -> dict[str, str]:
    return {"message": "Hello World"}
