# FinancIA

Plataforma de contabilidade preditiva: previsão de fluxo de caixa (Prophet /
ARIMA), categorização automática de transações (Random Forest) e detecção
de anomalias (Isolation Forest), com arquitetura de microsserviços em
FastAPI e frontend web.



## Como rodar o backend

Cada serviço roda em uma porta própria (arquitetura de microsserviços):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Em 4 terminais separados:
cd api_principal && uvicorn main:app --port 8000 --reload
cd ml_api         && uvicorn main:app --port 9000 --reload
cd api_fiscal     && uvicorn main:app --port 9100 --reload
cd api_alerta     && uvicorn main:app --port 9200 --reload
```

A `api_principal` espera um PostgreSQL local configurado em
`api_principal/database.py` (`DATABASE_URL`). Ajuste usuário/senha/porta
conforme seu ambiente e rode as migrações com `alembic upgrade head` dentro
de `api_principal/`.

## Como rodar o frontend

O frontend é estático (HTML/CSS/JS puro, sem build step) e consome as 4
APIs diretamente do navegador:

```bash
cd frontend
python -m http.server 5500
```

Acesse `http://localhost:5500`. Se as APIs estiverem em portas diferentes
de 8000/9000/9100/9200, ajuste `frontend/js/api.js`.

## Testar o motor de ML rapidamente

`POST /ml/upload-csv` (na `ml_api`, porta 9000) aceita um CSV com colunas
`data, tipo, valor` (e opcionalmente `categoria`), treina o pipeline
completo e retorna as métricas (MAPE, RMSE, acurácia de classificação,
anomalias detectadas). A tela **Previsões** do frontend faz isso pela
interface.
