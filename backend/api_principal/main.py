from fastapi import FastAPI, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from database import get_db
from schemas import Usuario, Login, Transacao as TxSchema
from users import cadastrar_usuario, login_usuario
from transacoes import registrar_transacao, listar_transacoes
from integrations.fiscal_api import enviar_para_fiscal
from integrations.ml_api import obter_previsao
from integrations.alertas_api import enviar_alerta_financeiro

app = FastAPI(title="FinancIA - API Principal")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------- USUÁRIOS -----------
@app.post("/usuario/cadastrar")
async def cadastrar(u: Usuario, db=Depends(get_db)):
    return await cadastrar_usuario(u, db)

@app.post("/usuario/login")
async def login(l: Login, db=Depends(get_db)):
    return await login_usuario(l, db)

# ----------- TRANSAÇÕES -----------
@app.post("/transacoes/registrar")
async def registrar(tx: TxSchema, email: str = Header(...), db=Depends(get_db)):
    resultado = await registrar_transacao(email, tx.dict(), db)

    # ALERTA automático
    if tx.tipo == "despesa" and tx.valor > 1000:
        enviar_alerta_financeiro(f"Despesa alta detectada: R${tx.valor}")

    return resultado

@app.get("/transacoes/listar")
async def listar(email: str = Header(...), db=Depends(get_db)):
    return await listar_transacoes(email, db)

# ----------- FISCAL -----------
@app.get("/fiscal/calcular")
async def calcular(email: str = Header(...), db=Depends(get_db)):
    transacoes = await listar_transacoes(email, db)
    tx_formatadas = [
        {
            "valor": t.valor,
            "tipo": t.tipo,
        }
        for t in transacoes
    ]
    return enviar_para_fiscal(tx_formatadas)

# ----------- PREVISÕES (ML) -----------
@app.get("/ml/previsao")
async def previsao():
    return obter_previsao()

@app.get("/")
def root():
    return {"status": "API Principal com PostgreSQL funcionando"}
