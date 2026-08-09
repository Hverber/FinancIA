from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from schemas import ( DadosCalculo, ResultadoImpostos, RegistroImpostos, ObrigaçõesUpdate)
from service import ( gerar_relatorio, exportar_dados_fiscais, emitir_alertas, registrar_impostos, atualizar_obrigacoes, obter_obrigacoes, receber_transacoes)

app = FastAPI(title="FinancIA - API Fiscal (Completa)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------ CALCULAR IMPOSTOS ------------
@app.post("/fiscal/calcular", response_model=ResultadoImpostos)
def calcular(dados: DadosCalculo):
    transacoes_formatadas = [
        {"valor": t.valor, "tipo": t.tipo} for t in dados.transacoes
    ]
    resultado = gerar_relatorio(transacoes_formatadas, dados.regime)
    return resultado

# ------------ RECEBER TRANSAÇÕES (API PRINCIPAL) ------------
@app.post("/fiscal/transacoes")
def receber(tx: list[dict]):
    return receber_transacoes(tx)

# ------------ REGISTRAR IMPOSTOS PAGOS ------------
@app.post("/fiscal/registros-impostos")
def registros(dados: RegistroImpostos):
    return registrar_impostos(dados.impostos)

# ------------ OBRIGAÇÕES FISCAIS ------------
@app.get("/fiscal/obrigacoes")
def obr():
    return obter_obrigacoes()

@app.post("/fiscal/atualizar-obrigacoes")
def obr_upd(dados: ObrigaçõesUpdate):
    return atualizar_obrigacoes(dados.obrigações)

# ------------ ALERTAS FISCAIS ------------
@app.get("/fiscal/alertas")
def alertas():
    return emitir_alertas()

# ------------ EXPORTAR PARA API ML ------------
@app.post("/fiscal/exportar")
def exportar(dados: dict):
    return exportar_dados_fiscais(dados)

@app.get("/")
def root():
    return {"status": "API Fiscal COMPLETA funcionando"}
