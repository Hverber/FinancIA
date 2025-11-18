import requests

def obter_previsao():
    try:
        resp = requests.get("http://localhost:9000/ml/prever")
        return resp.json()
    except:
        return {"erro": "API ML Offline"}
