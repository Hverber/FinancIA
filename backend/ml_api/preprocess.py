from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).parent / "data"
DATA_PATH.mkdir(exist_ok=True)

COLUNAS_OBRIGATORIAS = ["data", "tipo", "valor"]


def salvar_csv(uploaded_file) -> Path:
    file_path = DATA_PATH / "historico.csv"
    with open(file_path, "wb") as f:
        f.write(uploaded_file.file.read())
    return file_path


def _validar(df: pd.DataFrame) -> None:
    faltantes = [c for c in COLUNAS_OBRIGATORIAS if c not in df.columns]
    if faltantes:
        raise ValueError(f"Dados inválidos: faltam as colunas {faltantes}")


def _normalizar(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    _validar(df)

    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df = df.dropna(subset=["data", "valor"])
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    df = df.dropna(subset=["valor"])
    df["tipo"] = df["tipo"].str.lower().str.strip()

    if "categoria" not in df.columns:
        df["categoria"] = "nao_categorizado"
    df["categoria"] = df["categoria"].fillna("nao_categorizado")

    df = df.sort_values("data").reset_index(drop=True)
    return df


def tratar_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    return _normalizar(df)


def tratar_csv(caminho: Path) -> pd.DataFrame:
    df = pd.read_csv(caminho)
    return tratar_dataframe(df)


def tratar_json(dados: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(dados)
    return tratar_dataframe(df)


def construir_serie_diaria(df: pd.DataFrame) -> pd.DataFrame:

    receitas = df[df["tipo"] == "receita"].groupby("data")["valor"].sum()
    despesas = df[df["tipo"] == "despesa"].groupby("data")["valor"].sum()

    serie = pd.DataFrame({"receita": receitas, "despesa": despesas}).fillna(0.0)
    serie["fluxo_liquido"] = serie["receita"] - serie["despesa"]
    serie = serie.asfreq("D").fillna(0.0)  # preenche lacunas de dias sem lançamento
    serie = serie.reset_index().rename(columns={"data": "ds", "fluxo_liquido": "y"})
    return serie[["ds", "y", "receita", "despesa"]]


def construir_serie_semanal(df: pd.DataFrame) -> pd.DataFrame:

    df_idx = df.set_index("data")
    receitas = df_idx[df_idx["tipo"] == "receita"]["valor"].resample("W-MON").sum()
    despesas = df_idx[df_idx["tipo"] == "despesa"]["valor"].resample("W-MON").sum()

    serie = pd.DataFrame({"receita": receitas, "despesa": despesas}).fillna(0.0)
    serie["fluxo_liquido"] = serie["receita"] - serie["despesa"]
    serie = serie.asfreq("W-MON").fillna(0.0)
    serie = serie.reset_index().rename(columns={"data": "ds", "fluxo_liquido": "y"})
    return serie[["ds", "y", "receita", "despesa"]]


def construir_serie(df: pd.DataFrame, granularidade: str = "diaria") -> pd.DataFrame:
    if granularidade == "semanal":
        return construir_serie_semanal(df)
    return construir_serie_diaria(df)


def construir_features_classificacao(df: pd.DataFrame) -> pd.DataFrame:

    feats = df.copy()
    feats["dia_semana"] = feats["data"].dt.dayofweek
    feats["dia_mes"] = feats["data"].dt.day
    feats["mes"] = feats["data"].dt.month
    feats["tipo_receita"] = (feats["tipo"] == "receita").astype(int)
    return feats[["valor", "dia_semana", "dia_mes", "mes", "tipo_receita", "categoria"]]


def split_temporal(serie: pd.DataFrame, proporcao_treino: float = 0.8):
    """Divide a série respeitando a ordem temporal (holdout 80/20)."""
    corte = max(int(len(serie) * proporcao_treino), 1)
    treino = serie.iloc[:corte].reset_index(drop=True)
    teste = serie.iloc[corte:].reset_index(drop=True)
    return treino, teste
