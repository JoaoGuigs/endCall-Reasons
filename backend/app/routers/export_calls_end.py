from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.dependencies import ApiKeyDep, DbPoolDep
from app.schemas.agentCallsEnd import AgentCallsEndRequest
from app.services.export_calls import stream_agent_calls_end_csv

router = APIRouter()


@router.post(
    "/calls-endReasons/export",
    summary="Exportar relatório de auditoria de chamadas (CSV)",
    description="Faz o download em stream de todas as ligações suspeitas, sem travar a memória.",
    response_class=StreamingResponse,
)
async def export_agent_calls_end_reasons_csv(
    body: AgentCallsEndRequest,
    _api_key: ApiKeyDep,
    pool: DbPoolDep,
):
    _ = _api_key

    try:
        filename = f"auditoria_fraudes_{body.start_date}_a_{body.end_date}.csv"

        return StreamingResponse(
            stream_agent_calls_end_csv(pool, body),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno ao exportar o relatório.")
