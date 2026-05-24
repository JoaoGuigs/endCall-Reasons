from datetime import date
from functools import cache
from pydantic import BaseModel, Field


class AgentCallsEndRequest(BaseModel):
    start_date: date = Field(..., description="Data de inicio do periodo de analise")
    end_date: date = Field(..., description="Data de fim do periodo de analise")
    agents: list[str] | None = Field(default=None, description="Lista de IDs dos agentes")



"""As métricas calculadas de um único agente."""
class AgentCallsEndMetrics(BaseModel):
    agent:str
    queue: str
    total_suspeitas: int = 0
    desligou_na_cara: int = 0
    abandono_fantasma: int = 0


"""O JSON final que vai para o navegador."""
class AgentCallsEndResponse(BaseModel):
    cached: bool = False
    data: list[AgentCallsEndMetrics] 