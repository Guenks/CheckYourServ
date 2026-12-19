import sqlite3
from typing import Annotated, Literal
from urllib.parse import quote

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from auth import CurrentUser
from database import DB

router = APIRouter(prefix="/api/servers", tags=["servers"])

# External API link to mcserverstatus
API_BASE = "https://api.mcsrvstat.us"

# mcserverstatus ask for a descriptive User-Agent for API Call
HEADERS = {"User-Agent": "CheckYourServ"}

# Check url or IP pattern
ADDRESS_PATTERN = r"^[A-Za-z0-9.:\-\[\]]+$"


# Class for servers


# when added to DB
class ServerIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    # IP or DNS -> No "?" or "/" string to not alter with the API call to mcserverstatus
    address: Annotated[str, Field(min_length=1, max_length=253, pattern=ADDRESS_PATTERN)]
    edition: Literal["java", "bedrock"] = "java"


# when retrieved from DB
class ServerOut(ServerIn):
    id: int


# Classes for server status


class Player(BaseModel):
    name: str
    uuid: str | None = None


class Players(BaseModel):
    online: int = 0
    max: int = 0
    player_list: list[Player] | None = Field(default=None, alias="list")


class Motd(BaseModel):
    raw: list[str] = []
    clean: list[str] = []
    html: list[str] = []


class Protocol(BaseModel):
    version: int | None = None
    name: str | None = None


class NamedVersion(BaseModel):  # plugins and mods -> They have the same structure
    name: str
    version: str | None = None


class ServerStatus(BaseModel):
    online: bool
    ip: str | None = None
    port: int | str | None = None
    hostname: str | None = None
    version: str | None = None
    protocol: Protocol | None = None
    icon: str | None = None
    software: str | None = None
    gamemode: str | None = None
    motd: Motd | None = None
    players: Players | None = None
    plugins: list[NamedVersion] | None = None
    mods: list[NamedVersion] | None = None


def fetch_status(address: str, edition: str) -> ServerStatus:
    """Get server status with an address and its edition"""
    # get final URL
    if edition == "bedrock":
        prefix = "/bedrock/3"
    else:
        prefix = "/3"
    url = f"{API_BASE}{prefix}/{quote(address, safe=':')}"

    try:
        with httpx.Client(timeout=10, headers=HEADERS) as client:
            res = client.get(url)
            res.raise_for_status()  # get error if their one
            return ServerStatus.model_validate(res.json())
    except (httpx.HTTPError, ValueError):
        raise HTTPException(status_code=502, detail="Status API unreachable") from None


# API CALL #


# get all user's servers
@router.get("")
def list_servers(user: CurrentUser, db: DB) -> list[ServerOut]:
    rows = db.execute(
        "SELECT id, name, address, edition FROM servers WHERE user_id = ? ORDER BY id",
        (user["id"],),
    ).fetchall()
    return [ServerOut(**dict(r)) for r in rows]


# add a user's server
@router.post("", status_code=201)
def add_server(data: ServerIn, user: CurrentUser, db: DB) -> ServerOut:
    try:
        rq = db.execute(
            "INSERT INTO servers (user_id, name, address, edition) VALUES (?,?,?,?)",
            (user["id"], data.name, data.address, data.edition),
        )
        db.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Server already saved") from None
    return ServerOut(id=rq.lastrowid, **data.model_dump())


# delete a server from a user list
@router.delete("/{server_id}", status_code=204)
def delete_server(server_id: int, user: CurrentUser, db: DB) -> None:
    # No try needed because trying to delete a no existent row don't throw an error
    rq = db.execute(
        "DELETE FROM servers WHERE id = ? AND user_id = ?",
        (server_id, user["id"]),
    )
    db.commit()
    if rq.rowcount == 0:
        raise HTTPException(status_code=404, detail="Server not found")


# get server status
@router.get("/{server_id}/status", response_model_exclude_none=True)
def server_status(server_id: int, user: CurrentUser, db: DB) -> ServerStatus:
    """Get the status of a server in user's list"""
    row = db.execute(
        "SELECT address, edition FROM servers WHERE id = ? AND user_id = ?",
        (server_id, user["id"]),
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Server not found")
    return fetch_status(row["address"], row["edition"])


# Get a server status with its address
@router.get("/{address}")
def get_server_info(
    address: Annotated[str, Field(min_length=1, max_length=253, pattern=ADDRESS_PATTERN)],
    edition: Literal["java", "bedrock"] = "java",
) -> ServerStatus:
    """Get a server's status with its address"""
    return fetch_status(address, edition)
