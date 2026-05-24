import logging
from typing import Any

from fastapi import APIRouter, HTTPException

from app.dependencies import ApiKeyDep, DbPoolDep
from app.schemas.agentCallsEnd import AgentCallsEndRequest, AgentCallsEndResponse
from app.services.agent_calls_end import fetch_agent_calls_end_reasons

router = APIRouter()
logger = logging.getLogger(__name__)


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
    _ = _api_key

    try:
        generated_data = fetch_agent_calls_end_reasons(pool, body)
        real_data = [item async for item in generated_data]
        return {"cached": False, "data": real_data}

    except Exception as e:
        logger.error("Erro ao gerar relatório de motivos de encerramento de chamadas: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno ao processar o relatório.")
