import logging
from typing import Any

from fastapi import APIRouter, HTTPException

from app.dependencies import ApiKeyDep, DbPoolDep
from app.schemas.agent import AgentPerformaceRequest, AgentPerformaceResponse
from app.services.agent_performance import fetch_agent_performance

router = APIRouter()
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
    _ = _api_key

    try:
        real_data = await fetch_agent_performance(pool, body)
        return {"cached": False, "data": real_data}

    except Exception as e:
        logger.error("Erro ao gerar relatório de agentes: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno ao processar o relatório.")
