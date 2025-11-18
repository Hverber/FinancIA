from calculator import FiscalCalculator
from exporter import FiscalExporter
from storage import salvar_json, carregar_json

calc = FiscalCalculator()
exporter = FiscalExporter()

def gerar_relatorio(transacoes, regime):
    return calc.calcular_impostos(transacoes, regime)

def exportar_dados_fiscais(dados):
    return exporter.exportar_para_ml(dados)

def registrar_impostos(dados):
    salvar_json("impostos_registrados.json", dados)
    return {"status": "registrado", "dados": dados}

def atualizar_obrigacoes(dados):
    salvar_json("obrigações.json", dados)
    return {"status": "atualizado", "dados": dados}

def obter_obrigacoes():
    return carregar_json("obrigações.json")

def emitir_alertas():
    obr = obter_obrigacoes()
    alertas = [
        f"ATENÇÃO: {nome} vence em {data}"
        for nome, data in obr.items()
    ]
    return {"alertas": alertas}

def receber_transacoes(transacoes):
    salvar_json("transacoes_recebidas.json", {"transacoes": transacoes})
    return {"status": "recebido", "total": len(transacoes)}
