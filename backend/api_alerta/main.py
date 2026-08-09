from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from schemas import AlertaEntrada
from service import registrar_alertas, obter_alertas, limpar_alertas

app = FastAPI(title="FinancIA - API de Alertas")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- RECEBER ALERTAS DE OUTRAS APIs ----------
@app.post("/alertas/fiscais")
def alertas_fiscais(alertas: AlertaEntrada):
    return registrar_alertas(alertas.alertas, "fiscais")

@app.post("/alertas/ml")
def alertas_ml(alertas: AlertaEntrada):
    return registrar_alertas(alertas.alertas, "ml")

@app.post("/alertas/financeiros")
def alertas_fin(alertas: AlertaEntrada):
    return registrar_alertas(alertas.alertas, "financeiros")

# ---------- OBTER ALERTAS ----------
@app.get("/alertas/fiscais")
def get_fiscais():
    return obter_alertas("fiscais")

@app.get("/alertas/ml")
def get_ml():
    return obter_alertas("ml")

@app.get("/alertas/financeiros")
def get_financeiros():
    return obter_alertas("financeiros")

# ---------- LIMPAR ----------
@app.delete("/alertas/fiscais")
def clear_fiscais():
    return limpar_alertas("fiscais")

@app.delete("/alertas/ml")
def clear_ml():
    return limpar_alertas("ml")

@app.delete("/alertas/financeiros")
def clear_financeiros():
    return limpar_alertas("financeiros")

@app.get("/")
def root():
    return {"status": "API de Alertas funcionando"}
