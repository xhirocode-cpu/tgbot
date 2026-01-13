import aiomysql
import asyncio
from typing import Optional
from config import MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB

_pool: Optional[aiomysql.Pool] = None

async def init_db_pool(loop=None):
    global _pool
    if _pool is None:
        _pool = await aiomysql.create_pool(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            db=MYSQL_DB,
            autocommit=True,
            minsize=1,
            maxsize=10,
            loop=loop
        )
    return _pool

async def close_db_pool():
    global _pool
    if _pool:
        _pool.close()
        await _pool.wait_closed()
        _pool = None

async def execute(query, params=None):
    pool = await init_db_pool()
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute(query, params or [])
            return cur

async def fetchone(query, params=None):
    cur = await execute(query, params)
    return await cur.fetchone()

async def fetchall(query, params=None):
    cur = await execute(query, params)
    return await cur.fetchall()

async def fetchval(query, params=None):
    row = await fetchone(query, params)
    return row[0] if row else None

async def insert_and_getid(query, params=None):
    pool = await init_db_pool()
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute(query, params or [])
            return cur.lastrowid