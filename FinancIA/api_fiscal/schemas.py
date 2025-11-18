from pydantic import BaseModel
from typing import List, Dict

class TransacaoFiscal(BaseModel):
    valor: float
    tipo: str  # receita / despesa

class DadosCalculo(BaseModel):
    transacoes: List[TransacaoFiscal]
    regime: str  # simples, mei, lucro_presumido

class ResultadoImpostos(BaseModel):
    total_impostos: float
    impostos: Dict[str, float]
    receita_bruta: float

class RegistroImpostos(BaseModel):
    impostos: Dict[str, float]

class ObrigaçõesUpdate(BaseModel):
    obrigações: Dict[str, str]
