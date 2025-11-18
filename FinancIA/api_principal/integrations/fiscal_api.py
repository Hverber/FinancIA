import requests

def enviar_para_fiscal(transacoes, regime="simples"):
    try:
        resp = requests.post(
            "http://localhost:9100/fiscal/calcular",
            json={"transacoes": transacoes, "regime": regime}
        )
        return resp.json()
    except:
        return {"erro": "API Fiscal Offline"}
