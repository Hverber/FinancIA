from pydantic import BaseModel
from typing import List

class Usuario(BaseModel):
    nome: str
    email: str
    senha: str

class Login(BaseModel):
    email: str
    senha: str

class Transacao(BaseModel):
    valor: float
    tipo: str       # receita ou despesa
    categoria: str
    descricao: str
