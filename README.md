# FinancIA

Plataforma de contabilidade preditiva: previsão de fluxo de caixa (Prophet /
ARIMA), categorização automática de transações (Random Forest) e detecção
de anomalias (Isolation Forest), com arquitetura de microsserviços em
FastAPI e frontend web.

## O que mudou nesta versão

- **`backend/ml_api`**: o motor de ML deixou de ser uma heurística de média
  simples e passou a treinar de fato Prophet e ARIMA (escolhendo o de menor
  MAPE via holdout 80/20), Random Forest para categorização de transações e
  Isolation Forest para detecção de anomalias — reproduzindo o Algoritmo 1
  do artigo. Corrigido também o bug de import `preprocess` vs `prepocess`.
- **Granularidade diária/semanal**: `/ml/upload-csv` e `/ml/treinar` aceitam
  `granularidade=diaria` (padrão) ou `granularidade=semanal`. Ver
  `nota_para_o_artigo.txt` para um achado relevante sobre esse ponto.
- **MAPE robusto**: pontos com valor real muito próximo de zero (comum em
  fluxo de caixa líquido, que oscila entre positivo e negativo) deixaram de
  inflar artificialmente o MAPE — agora só entram no cálculo pontos com
  |valor| ≥ 10% da escala média da série.
- **`backend/api_principal`**: `listar_transacoes` agora serializa os
  registros corretamente (antes retornava objetos ORM, o que quebrava a
  resposta da API); CORS habilitado.
- **`backend/api_fiscal` / `backend/api_alerta`**: CORS habilitado para
  permitir chamadas do frontend.
- **`frontend/`**: interface web completa (antes inexistente), com 6 telas:
  login, cadastro, dashboard, lançamentos, previsões (ML, com seletor de
  granularidade) e fiscal/alertas.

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
