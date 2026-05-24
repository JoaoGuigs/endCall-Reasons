import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

# Importamos as funções da piscina de conexões
from app.database import get_db_pool, close_db_pool
# Importamos a rota que criamos no Passo 2
from app.routers.agents import router as agents_router

# Configuração básica para vermos os avisos no terminal
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ==========================================
    # 1. O QUE RODA AO LIGAR O SERVIDOR
    # ==========================================
    logger.info("Iniciando a API e abrindo a piscina do MySQL...")
    await get_db_pool()  # Abre as conexões com o banco
    
    yield  # Aqui a API fica "pausada" atendendo os usuários
    
    # ==========================================
    # 2. O QUE RODA AO DESLIGAR O SERVIDOR
    # ==========================================
    logger.info("Desligando a API e fechando as conexões de forma segura...")
    await close_db_pool()  # Esvazia a piscina


# Inicializamos o FastAPI passando o nosso ciclo de vida
app = FastAPI(
    title="PBX Analytics API",
    description="API de alta performance para relatórios do Call Center",
    version="1.0.0",
    lifespan=lifespan
)

# Conectamos o nosso arquivo de rotas (o endpoint /reports/agents/performance)
app.include_router(agents_router)


# Uma rota raiz só para testarmos se o servidor está no ar
@app.get("/")
async def root():
    return {"status": "online", "message": "API rodando! Acesse /docs para ver o Swagger."}