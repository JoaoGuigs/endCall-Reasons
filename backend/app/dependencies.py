from typing import Annotated
from fastapi import Depends, Header, HTTPException
import aiomysql
from app.config import settings
from app.database import get_db_pool


async def verify_api_key(x_api_key: str = Header(..., alias="X-API-Key")) -> str:
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="API Key inválida")
    return x_api_key


ApiKeyDep = Annotated[str, Depends(verify_api_key)]
DbPoolDep = Annotated[aiomysql.Pool, Depends(get_db_pool)]