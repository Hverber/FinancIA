from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from schemas import (
    CategorizacaoEntrada,
    CategorizacaoSaida,
    DadosTransacoes,
    MetricasTreino,
    PrevisaoSaida,
)
from service import (
    categorizar,
    gerar_previsao,
    obter_metricas,
    treinar_de_csv,
    treinar_de_json,
)

app = FastAPI(title="FinancIA - API Machine Learning")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/ml/upload-csv", response_model=MetricasTreino)
def upload_csv(file: UploadFile = File(...), granularidade: str = "diaria"):

    try:
        return treinar_de_csv(file, granularidade)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/ml/treinar", response_model=MetricasTreino)
def treinar(dados: DadosTransacoes):

    try:
        return treinar_de_json(dados, dados.granularidade)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/ml/prever", response_model=PrevisaoSaida)
def prever(horizonte: int = 30):

    try:
        return gerar_previsao(horizonte)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.post("/ml/categorizar", response_model=CategorizacaoSaida)
def categorizar_transacao(entrada: CategorizacaoEntrada):

    try:
        return categorizar(entrada.valor, entrada.data, entrada.tipo)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.get("/ml/metricas")
def metricas():

    try:
        return obter_metricas()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.get("/")
def root():
    return {"status": "API ML do FinancIA funcionando"}
