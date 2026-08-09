from __future__ import annotations

import json
import pickle
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import accuracy_score, mean_squared_error
from sklearn.preprocessing import LabelEncoder

warnings.filterwarnings("ignore")

MODELS_PATH = Path(__file__).parent / "models"
MODELS_PATH.mkdir(exist_ok=True)


MAPE_ACEITAVEL = 15.0


def _mape(y_real: np.ndarray, y_previsto: np.ndarray) -> float:

    y_real = np.asarray(y_real, dtype=float)
    y_previsto = np.asarray(y_previsto, dtype=float)

    escala = np.mean(np.abs(y_real)) if len(y_real) else 0.0
    limiar = max(escala * 0.10, 1e-6)
    mask = np.abs(y_real) >= limiar

    if not mask.any():
        return 0.0
    return float(np.mean(np.abs((y_real[mask] - y_previsto[mask]) / y_real[mask])) * 100)


def _rmse(y_real: np.ndarray, y_previsto: np.ndarray) -> float:
    return float(np.sqrt(mean_squared_error(y_real, y_previsto)))


class ForecasterProphet:

    nome = "Prophet"

    def __init__(self, freq: str = "D"):
        self.freq = freq
        self.modelo = None

    def treinar(self, treino: pd.DataFrame):
        from prophet import Prophet

        self.modelo = Prophet(
            daily_seasonality=False,
            weekly_seasonality=(self.freq == "D"),
            yearly_seasonality=len(treino) >= (365 if self.freq == "D" else 52),
        )
        self.modelo.fit(treino[["ds", "y"]])

    def prever(self, horizonte: int) -> np.ndarray:
        futuro = self.modelo.make_future_dataframe(periods=horizonte, freq=self.freq)
        forecast = self.modelo.predict(futuro)
        return forecast["yhat"].tail(horizonte).to_numpy()


class ForecasterARIMA:

    nome = "ARIMA"

    def __init__(self, order=(2, 1, 2)):
        self.order = order
        self.modelo_ajustado = None

    def treinar(self, treino: pd.DataFrame):
        from statsmodels.tsa.arima.model import ARIMA

        serie = treino["y"].astype(float).to_numpy()
        modelo = ARIMA(serie, order=self.order)
        self.modelo_ajustado = modelo.fit()

    def prever(self, horizonte: int) -> np.ndarray:
        return np.asarray(self.modelo_ajustado.forecast(steps=horizonte))


class SeriesForecaster:

    def __init__(self, freq: str = "D"):
        self.freq = freq
        self.melhor_modelo = None
        self.melhor_nome = None
        self.metricas: dict[str, dict[str, float]] = {}
        self.ultimo_valor_ds = None

    def treinar_e_avaliar(self, treino: pd.DataFrame, teste: pd.DataFrame):
        candidatos = [ForecasterProphet(freq=self.freq), ForecasterARIMA()]
        resultados = {}

        for candidato in candidatos:
            try:
                candidato.treinar(treino)
                previsto = candidato.prever(horizonte=max(len(teste), 1))
                if len(teste) > 0:
                    real = teste["y"].to_numpy()
                    previsto_alinhado = previsto[: len(real)]
                    mape = _mape(real, previsto_alinhado)
                    rmse = _rmse(real, previsto_alinhado)
                else:
                    mape, rmse = 0.0, 0.0

                resultados[candidato.nome] = {
                    "mape": round(mape, 2),
                    "rmse": round(rmse, 2),
                    "aceitavel": mape <= MAPE_ACEITAVEL,
                }
            except Exception as exc:  # modelo falhou (ex.: série muito curta)
                resultados[candidato.nome] = {
                    "mape": None,
                    "rmse": None,
                    "aceitavel": False,
                    "erro": str(exc),
                }
                continue

            resultados[candidato.nome]["_instancia"] = candidato

        self.metricas = {k: {kk: vv for kk, vv in v.items() if kk != "_instancia"}
                          for k, v in resultados.items()}

        # Seleciona o modelo de menor MAPE dentre os que treinaram com sucesso
        validos = {k: v for k, v in resultados.items() if v.get("mape") is not None}
        if not validos:
            raise RuntimeError("Nenhum modelo de previsão pôde ser treinado com os dados fornecidos.")

        melhor_nome = min(validos, key=lambda k: validos[k]["mape"])
        melhor = validos[melhor_nome]


        instancia = melhor["_instancia"]
        if not melhor["aceitavel"]:
            base_completa = pd.concat([treino, teste], ignore_index=True) if len(teste) else treino
            instancia.treinar(base_completa)

        self.melhor_modelo = instancia
        self.melhor_nome = melhor_nome
        self.ultimo_valor_ds = (pd.concat([treino, teste]) if len(teste) else treino)["ds"].max()
        return self.metricas, self.melhor_nome

    def prever_proximos(self, horizonte: int = 30) -> list[dict[str, Any]]:
        if self.melhor_modelo is None:
            raise RuntimeError("Nenhum modelo treinado ainda.")
        valores = self.melhor_modelo.prever(horizonte)
        passo = pd.Timedelta(days=1) if self.freq == "D" else pd.Timedelta(weeks=1)
        datas = pd.date_range(
            start=pd.Timestamp(self.ultimo_valor_ds) + passo,
            periods=horizonte,
            freq=self.freq,
        )
        return [
            {"data": d.strftime("%Y-%m-%d"), "fluxo_previsto": round(float(v), 2)}
            for d, v in zip(datas, valores)
        ]


class TransactionClassifier:

    nome = "RandomForest"

    def __init__(self):
        self.modelo: RandomForestClassifier | None = None
        self.encoder_categoria = LabelEncoder()
        self.acuracia = None

    def treinar_e_avaliar(self, feats: pd.DataFrame):
        if feats["categoria"].nunique() < 2 or len(feats) < 10:
            self.acuracia = None
            return {"acuracia": None, "aviso": "dados insuficientes para treinar classificador"}

        y = self.encoder_categoria.fit_transform(feats["categoria"])
        X = feats[["valor", "dia_semana", "dia_mes", "mes", "tipo_receita"]]

        corte = int(len(X) * 0.8)
        X_treino, X_teste = X.iloc[:corte], X.iloc[corte:]
        y_treino, y_teste = y[:corte], y[corte:]

        self.modelo = RandomForestClassifier(n_estimators=200, random_state=42)
        self.modelo.fit(X_treino, y_treino)

        if len(X_teste) > 0:
            previsto = self.modelo.predict(X_teste)
            self.acuracia = round(float(accuracy_score(y_teste, previsto)) * 100, 2)
        else:
            self.acuracia = None

        return {"acuracia": self.acuracia}

    def categorizar(self, valor: float, data: pd.Timestamp, tipo: str):
        if self.modelo is None:
            return None
        linha = pd.DataFrame([{
            "valor": valor,
            "dia_semana": data.dayofweek,
            "dia_mes": data.day,
            "mes": data.month,
            "tipo_receita": int(tipo == "receita"),
        }])
        pred = self.modelo.predict(linha)[0]
        return self.encoder_categoria.inverse_transform([pred])[0]


class AnomalyDetector:

    nome = "IsolationForest"

    def __init__(self, contaminacao: float = 0.05):
        self.modelo = IsolationForest(contamination=contaminacao, random_state=42)
        self.treinado = False

    def treinar_e_detectar(self, feats: pd.DataFrame) -> pd.Series:
        if len(feats) < 10:
            self.treinado = False
            return pd.Series([False] * len(feats), index=feats.index)

        X = feats[["valor", "dia_semana", "dia_mes", "mes", "tipo_receita"]]
        rotulos = self.modelo.fit_predict(X)
        self.treinado = True
        return pd.Series(rotulos == -1, index=feats.index)  # True = anomalia


class ModeloFinancIA:

    def __init__(self, granularidade: str = "diaria"):
        self.granularidade = granularidade
        freq = "D" if granularidade == "diaria" else "W-MON"
        self.forecaster = SeriesForecaster(freq=freq)
        self.classifier = TransactionClassifier()
        self.anomaly_detector = AnomalyDetector()
        self.metricas: dict[str, Any] = {}

    def treinar(self, serie: pd.DataFrame, feats: pd.DataFrame, treino_serie, teste_serie):
        metricas_forecast, melhor_modelo = self.forecaster.treinar_e_avaliar(treino_serie, teste_serie)
        metricas_classificacao = self.classifier.treinar_e_avaliar(feats)
        anomalias = self.anomaly_detector.treinar_e_detectar(feats)

        self.metricas = {
            "granularidade": self.granularidade,
            "previsao": metricas_forecast,
            "modelo_selecionado": melhor_modelo,
            "classificacao": metricas_classificacao,
            "anomalias_detectadas": int(anomalias.sum()),
            "total_registros": int(len(feats)),
        }
        self._salvar()
        return self.metricas

    def prever(self, horizonte: int = 30):
        return self.forecaster.prever_proximos(horizonte)

    def categorizar_transacao(self, valor: float, data: str, tipo: str):
        return self.classifier.categorizar(valor, pd.Timestamp(data), tipo)

    def _salvar(self):
        with open(MODELS_PATH / "modelo_treinado.pkl", "wb") as f:
            pickle.dump(self, f)
        with open(MODELS_PATH / "metricas.json", "w", encoding="utf-8") as f:
            json.dump(self.metricas, f, ensure_ascii=False, indent=2, default=str)

    @classmethod
    def carregar(cls) -> "ModeloFinancIA":
        caminho = MODELS_PATH / "modelo_treinado.pkl"
        if not caminho.exists():
            raise FileNotFoundError("Nenhum modelo foi treinado ainda.")
        with open(caminho, "rb") as f:
            return pickle.load(f)
