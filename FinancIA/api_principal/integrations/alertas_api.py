# integrations/alertas_api.py
import requests

def enviar_alerta_financeiro(msg):
    payload = {"alertas": [{"tipo": "financeiro", "mensagem": msg}]}

    try:
        resp = requests.post("http://localhost:9200/alertas/financeiros", json=payload)
        return resp.json()
    except:
        return {"erro": "API Alertas Offline"}
