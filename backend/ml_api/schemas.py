from typing import Optional

from pydantic import BaseModel, Field


class Transacao(BaseModel):
    data: str = Field(..., description="Data no formato YYYY-MM-DD")
    tipo: str = Field(..., description="'receita' ou 'despesa'")
    valor: float
    categoria: Optional[str] = None


class DadosTransacoes(BaseModel):
    transacoes: list[Transacao]
    granularidade: str = Field("diaria", description="'diaria' ou 'semanal'")


class MetricasModelo(BaseModel):
    mape: Optional[float] = None
    rmse: Optional[float] = None
    aceitavel: Optional[bool] = None
    erro: Optional[str] = None


class MetricasTreino(BaseModel):
    granularidade: str
    previsao: dict[str, MetricasModelo]
    modelo_selecionado: str
    classificacao: dict
    anomalias_detectadas: int
    total_registros: int


class PontoPrevisao(BaseModel):
    data: str
    fluxo_previsto: float


class PrevisaoSaida(BaseModel):
    modelo_utilizado: str
    granularidade: str
    horizonte: int
    previsao: list[PontoPrevisao]


class CategorizacaoEntrada(BaseModel):
    valor: float
    data: str
    tipo: str


class CategorizacaoSaida(BaseModel):
    categoria_prevista: Optional[str]
