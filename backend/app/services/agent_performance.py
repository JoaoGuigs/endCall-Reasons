from typing import Any
import aiomysql
from app.schemas.agent import AgentPerformaceRequest, AgentMetrics


def _build_agent_filters(request: AgentPerformaceRequest) -> tuple[str, list[Any]]:
    """Monta os filtros dinâmicos de data e agentes para o SQL (O construtor de Lego)."""
    clauses = []
    params = []

    clauses.append("calldate >= %s")
    params.append(f"{request.start_date} 00:00:00")

    clauses.append("calldate <= %s")
    params.append(f"{request.end_date} 23:59:59")

    if request.agents:
        placeholders = ",".join(["%s"] * len(request.agents))
        clauses.append(f"member IN ({placeholders})")
        params.extend(request.agents)

    where_sql = " WHERE " + " AND ".join(clauses)
    return where_sql, params


async def fetch_agent_performance(pool: aiomysql.Pool, request: AgentPerformaceRequest) -> list[AgentMetrics]:
    """Vai no MySQL, agrupa os dados por agente e devolve a lista de métricas."""

    where_sql, params = _build_agent_filters(request)

    # A nossa query que soma tudo usando o GROUP BY no campo `member`
    # Obs: Estou assumindo que 'answered' é 1 quando atende e 0 quando não atende.
    # O IFNULL ajuda caso o MySQL retorne nulo em agentes que não falaram nada.
    sql = f"""
        SELECT 
            member AS agent,
            SUM(answered) AS total_answered,
            SUM(IFNULL(talk_time, 0)) AS total_talk_time_seconds,
            SUM(CASE WHEN answered = 0 THEN 1 ELSE 0 END) AS ring_no_answer
        FROM PBX_QUEUEMON
        {where_sql}
        AND member IS NOT NULL AND member != ''
        GROUP BY member
    """

    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cur:
            await cur.execute(sql, params)
            rows = await cur.fetchall()

            metrics_list = []
            for row in rows:
                metrics_list.append(AgentMetrics(
                    agent=str(row["agent"]),
                    total_answered=int(row["total_answered"] or 0),
                    total_talk_time_seconds=int(row["total_talk_time_seconds"] or 0),
                    ring_no_answer=int(row["ring_no_answer"] or 0)
                ))

            return metrics_list
