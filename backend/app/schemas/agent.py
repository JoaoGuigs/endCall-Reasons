from datetime import date
from functools import cache
from pydantic import BaseModel, Field


"""Dados que o front end deve mandar para a request do relatorio de performance do agente"""

class AgentPerformaceRequest(BaseModel):
    start_date: date = Field(..., description="Data de inicio do periodo de analise")
    end_date: date = Field(..., description="Data de fim do periodo de analise")
    agents: list[str] | None = Field(default=None, description="Lista de IDs dos agentes")


"""As métricas calculadas de um único agente."""
class AgentMetrics(BaseModel):
    agent:str
    total_answered: int = 0
    total_talk_time_seconds: int = 0
    ring_no_answer: int = 0


"""O JSON final que vai para o navegador."""
class AgentPerformaceResponse(BaseModel):
    cached: bool = False
    data: list[AgentMetrics] 