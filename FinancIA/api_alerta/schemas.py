from pydantic import BaseModel
from typing import List, Dict

class Alerta(BaseModel):
    tipo: str    # fiscal, ml, financeiro, sistema
    mensagem: str

class AlertaEntrada(BaseModel):
    alertas: List[Alerta]
