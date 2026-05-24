import logging
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from typing import Any
from app.services.agent_performance import fetch_agent_performance
from app.services.agent_calls_end import fetch_agent_calls_end_reasons
# Importamos os schemas que você acabou de criar!
from app.schemas.agent import AgentPerformaceRequest, AgentPerformaceResponse
# Importamos as dependências do banco (ajuste o caminho se no seu projeto for diferente)
from app.dependencies import ApiKeyDep, DbPoolDep
from app.schemas.agentCallsEnd import AgentCallsEndRequest, AgentCallsEndResponse


router = APIRouter(prefix="/reports/agents", tags=["agents"])
logger = logging.getLogger(__name__)

@router.post(
    "/performance",
    response_model=AgentPerformaceResponse,
    summary="Relatório de performance dos agentes",
    description="Retorna métricas agregadas de chamadas por agente (atendidas, tempo de fala, ring_no_answer).",
)
async def get_agent_performance(
    body: AgentPerformaceRequest,
    _api_key: ApiKeyDep,
    pool: DbPoolDep,
) -> Any:
    """Endpoint que processa e retorna o relatório de performance."""
    _ = _api_key  # Valida a API Key, mas não usa o valor do token aqui
    
    try:
        real_data = await fetch_agent_performance(pool, body)
        return{"cached": False, "data": real_data}

        
    except Exception as e:
        logger.error("Erro ao gerar relatório de agentes: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno ao processar o relatório.")


@router.post(
    "/calls-endReasons",
    response_model=AgentCallsEndResponse,
    summary="Relatório de motivos de encerramento de chamadas dos agentes",
    description="Retorna os motivos de encerramento de chamadas por agente e fila.",
)
async def get_agent_calls_end_reasons(
    body: AgentCallsEndRequest,
    _api_key: ApiKeyDep,
    pool: DbPoolDep,
) -> Any:
    """Endpoint que processa e retorna o relatório de motivos de encerramento de chamadas."""
    _ = _api_key  # Valida a API Key, mas não usa o valor do token aqui
    try:
        real_data = await fetch_agent_calls_end_reasons(pool, body)
        return{"cached": False, "data": real_data}
    except Exception as e:
        logger.error("Erro ao gerar relatório de motivos de encerramento de chamadas: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno ao processar o relatório.")