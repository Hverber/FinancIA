import pandas as pd

from model import ModeloFinancIA
from preprocess import (
    construir_features_classificacao,
    construir_serie,
    salvar_csv,
    split_temporal,
    tratar_csv,
    tratar_json,
)
from schemas import DadosTransacoes

_modelo_atual: ModeloFinancIA | None = None


def _treinar_a_partir_de(df: pd.DataFrame, granularidade: str = "diaria") -> dict:
    global _modelo_atual

    serie = construir_serie(df, granularidade)
    feats = construir_features_classificacao(df)
    treino, teste = split_temporal(serie, proporcao_treino=0.8)

    _modelo_atual = ModeloFinancIA(granularidade=granularidade)
    metricas = _modelo_atual.treinar(serie, feats, treino, teste)
    return metricas


def treinar_de_csv(arquivo, granularidade: str = "diaria") -> dict:
    caminho = salvar_csv(arquivo)
    df = tratar_csv(caminho)
    return _treinar_a_partir_de(df, granularidade)


def treinar_de_json(payload: DadosTransacoes, granularidade: str = "diaria") -> dict:
    dados = [t.dict() for t in payload.transacoes]
    df = tratar_json(dados)
    return _treinar_a_partir_de(df, granularidade)


def _obter_modelo() -> ModeloFinancIA:
    global _modelo_atual
    if _modelo_atual is not None:
        return _modelo_atual
    _modelo_atual = ModeloFinancIA.carregar()
    return _modelo_atual


def gerar_previsao(horizonte: int = 30) -> dict:
    modelo = _obter_modelo()
    previsao = modelo.prever(horizonte)
    return {
        "modelo_utilizado": modelo.forecaster.melhor_nome,
        "granularidade": modelo.granularidade,
        "horizonte": horizonte,
        "previsao": previsao,
    }


def categorizar(valor: float, data: str, tipo: str) -> dict:
    modelo = _obter_modelo()
    categoria = modelo.categorizar_transacao(valor, data, tipo)
    return {"categoria_prevista": categoria}


def obter_metricas() -> dict:
    modelo = _obter_modelo()
    return modelo.metricas
