class FiscalCalculator:

    def calcular_impostos(self, transacoes, regime="simples"):
        receita = sum(t["valor"] for t in transacoes if t["tipo"] == "receita")
        despesas = sum(t["valor"] for t in transacoes if t["tipo"] == "despesa")

        if regime == "simples":
            aliquota = 0.06
        elif regime == "mei":
            aliquota = 0.02
        elif regime == "lucro_presumido":
            aliquota = 0.15
        else:
            aliquota = 0.10

        imposto_total = receita * aliquota

        detalhamento = {
            "INSS": receita * 0.03,
            "ISS": receita * 0.02,
            "ICMS": receita * 0.01
        }

        return {
            "total_impostos": imposto_total,
            "impostos": detalhamento,
            "receita_bruta": receita
        }
