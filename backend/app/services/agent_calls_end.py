import aiomysql
from app.schemas.agentCallsEnd import AgentCallsEndRequest, AgentCallsEndMetrics
from app.services.agent_performance import _build_agent_filters
from typing import AsyncGenerator


# Relatório de motivos de encerramento de chamadas dos agentes
# Relatório DETALHADO de motivos de encerramento de chamadas dos agentes (As 97 linhas)
async def fetch_agent_calls_end_reasons(pool: aiomysql.Pool, request: AgentCallsEndRequest) -> AsyncGenerator[AgentCallsEndMetrics, None]:
    """Vai no MySQL, busca o extrato de todas as chamadas suspeitas soltas (sem agrupar)."""

    where_sql, params = _build_agent_filters(request)

    # ARRANQUEI O GROUP BY! Agora vem linha por linha do banco.
    sql = f"""
        SELECT 
            member AS agent,
            queue,
            1 AS total_suspeitas, -- Como é 1 linha só, cada linha representa 1 suspeita
            CASE WHEN answered = 1 AND talk_time < 5 THEN 1 ELSE 0 END AS desligou_na_cara,
            CASE WHEN answered = 0 AND duration < 5 THEN 1 ELSE 0 END AS abandono_fantasma
        FROM PBX_QUEUEMON
        {where_sql}
        AND member IS NOT NULL AND member != ''
        AND (
            (answered = 1 AND talk_time > 0 AND talk_time < 5) 
            OR 
            (answered = 0 AND duration < 5)
        )
        ORDER BY calldate DESC
    """

    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cur:
            await cur.execute(sql, params)
            while True:
                rows = await cur.fetchmany(100)

                if not rows:
                    break    
            for row in rows:
                yield AgentCallsEndMetrics(
                    agent=str(row["agent"]),
                    queue=str(row["queue"]),
                    total_suspeitas=int(row["total_suspeitas"] or 0),
                    desligou_na_cara=int(row["desligou_na_cara"] or 0),
                    abandono_fantasma=int(row["abandono_fantasma"] or 0)
                )
