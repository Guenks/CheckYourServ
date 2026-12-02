import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated, Any, Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import Field

from auth import router as auth_router
from database import init_db
from my_servers import ADDRESS_PATTERN, fetch_status
from my_servers import router as servers_router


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


@app.get("/api/servers/{address}")
def get_server_info(
    address: Annotated[str, Field(min_length=1, max_length=253, pattern=ADDRESS_PATTERN)],
    edition: Literal["java", "bedrock"] = "java",
) -> Any:
    return fetch_status(address, edition)
