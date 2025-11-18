import requests
from storage import salvar_json

class FiscalExporter:

    def exportar_para_ml(self, dados_fiscais):
        salvar_json("fiscal_export.json", dados_fiscais)

        try:
            resposta = requests.post(
                "http://localhost:9000/ml/treinar",
                json=dados_fiscais,
                timeout=5
            )
            return {
                "status": "enviado",
                "ml_response": resposta.json()
            }
        except Exception:
            return {"status": "erro ao enviar para ML"}
