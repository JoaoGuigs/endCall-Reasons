import aiomysql
from typing import AsyncGenerator
from app.schemas.agentCallsEnd import AgentCallsEndRequest
from app.services.agent_performance import _build_agent_filters

# NOVO GERADOR PARA O EXCEL/CSV
async def stream_agent_calls_end_csv(pool: aiomysql.Pool, request: AgentCallsEndRequest) -> AsyncGenerator[str, None]:
    """Vai no MySQL em lotes, formata os dados como CSV e cospe linha por linha."""
    
    where_sql, params = _build_agent_filters(request)
    
    # Query detalhada puxando os dados reais das chamadas para auditoria
    sql = f"""
        SELECT 
            calldate,
            member AS agent,
            queue,
            talk_time,
            duration,
            CASE 
                WHEN answered = 1 AND talk_time < 5 THEN 'Desligou na cara (< 5s)'
                WHEN answered = 0 AND duration < 5 THEN 'Abandono Fantasma (< 5s)'
                ELSE 'Motivo Desconhecido'
            END AS motivo_suspeita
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
            
            # 1. O PRIMEIRO YIELD: Escrevemos o cabeçalho do arquivo CSV
            yield "Data e Hora,Ramal do Agente,Fila,Tempo Falado(s),Duracao Total(s),Motivo Suspeito\n"
            
            # 2. O MOTOR DE ALTA PERFORMANCE
            while True:
                rows = await cur.fetchmany(1000)
                if not rows:
                    break  # Acabou a picanha, sai do loop!
                
                # 3. Formata cada linha do banco como um texto separado por vírgula
                for row in rows:
                    calldate = str(row["calldate"])
                    agent = str(row["agent"])
                    queue = str(row["queue"])
                    talk_time = str(row["talk_time"])
                    duration = str(row["duration"])
                    motivo = str(row["motivo_suspeita"])
                    
                    # Cospe a linha formatada com uma quebra de linha (\n) no final
                    yield f"{calldate},{agent},{queue},{talk_time},{duration},{motivo}\n"