import aiomysql
from app.config import settings

# Variável global que vai guardar a piscina de conexões
db_pool = None

async def get_db_pool() -> aiomysql.Pool:
    """Cria ou retorna a piscina de conexões com o MySQL."""
    global db_pool
    
    # Se a piscina não existe ainda, nós construímos
    if db_pool is None:
        db_pool = await aiomysql.create_pool(
            host=settings.db_host,
            port=settings.db_port,
            user=settings.db_user,
            password=settings.db_password,
            db=settings.db_name,
            minsize=1,  # Mínimo de conexões abertas esperando
            maxsize=10, # Máximo de conexões simultâneas
            autocommit=True
        )
    
    return db_pool

async def close_db_pool():
    """Fecha todas as conexões quando a API desligar."""
    global db_pool
    if db_pool is not None:
        db_pool.close()
        await db_pool.wait_closed()