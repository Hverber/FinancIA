from storage import salvar_arquivo, carregar_arquivo

def registrar_alertas(alertas, categoria):
    nome_arquivo = f"alertas_{categoria}.json"
    salvar_arquivo(nome_arquivo, {"alertas": alertas})
    return {"status": "registrado", "qtd": len(alertas)}

def obter_alertas(categoria):
    nome_arquivo = f"alertas_{categoria}.json"
    return carregar_arquivo(nome_arquivo)

def limpar_alertas(categoria):
    nome_arquivo = f"alertas_{categoria}.json"
    salvar_arquivo(nome_arquivo, {"alertas": []})
    return {"status": "limpo"}
