import json
from pathlib import Path

DATA_PATH = Path("data/")
DATA_PATH.mkdir(exist_ok=True)

def salvar_json(nome, conteudo):
    caminho = DATA_PATH / nome
    with open(caminho, "w") as f:
        json.dump(conteudo, f, indent=4, ensure_ascii=False)
    return caminho

def carregar_json(nome):
    caminho = DATA_PATH / nome
    if caminho.exists():
        with open(caminho, "r") as f:
            return json.load(f)
    return {}
