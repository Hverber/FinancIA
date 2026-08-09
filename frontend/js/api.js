/**
 * api.js — Cliente HTTP central do frontend FinancIA.
 * Cada microsserviço do backend roda em uma porta própria, seguindo a
 * arquitetura descrita no artigo (Figura 1).
 */
const API = {
  PRINCIPAL: "http://localhost:8000",
  ML: "http://localhost:9000",
  FISCAL: "http://localhost:9100",
  ALERTA: "http://localhost:9200",
};

function getEmail() {
  return localStorage.getItem("financia_email");
}

function getToken() {
  return localStorage.getItem("financia_token");
}

function isAuthenticated() {
  return Boolean(getToken() && getEmail());
}

function logout() {
  localStorage.removeItem("financia_token");
  localStorage.removeItem("financia_email");
  localStorage.removeItem("financia_nome");
  window.location.href = "login.html";
}

function requireAuth() {
  if (!isAuthenticated()) {
    window.location.href = "login.html";
  }
}

async function apiFetch(baseUrl, path, { method = "GET", body, headers = {}, isForm = false } = {}) {
  const finalHeaders = { ...headers };
  if (!isForm) finalHeaders["Content-Type"] = "application/json";
  const email = getEmail();
  if (email) finalHeaders["email"] = email;

  let resp;
  try {
    resp = await fetch(`${baseUrl}${path}`, {
      method,
      headers: finalHeaders,
      body: isForm ? body : body ? JSON.stringify(body) : undefined,
    });
  } catch (err) {
    throw new Error(
      `Não foi possível conectar em ${baseUrl}. Verifique se o serviço está rodando.`
    );
  }

  let data = null;
  try {
    data = await resp.json();
  } catch (_) {
    /* resposta sem corpo JSON */
  }

  if (!resp.ok) {
    const msg = data?.detail || data?.erro || `Erro ${resp.status}`;
    throw new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
  }
  return data;
}

/* ---------------- API Principal (auth + transações + orquestração) ---------------- */
const PrincipalAPI = {
  cadastrar: (nome, email, senha) =>
    apiFetch(API.PRINCIPAL, "/usuario/cadastrar", { method: "POST", body: { nome, email, senha } }),
  login: (email, senha) =>
    apiFetch(API.PRINCIPAL, "/usuario/login", { method: "POST", body: { email, senha } }),
  registrarTransacao: (tx) =>
    apiFetch(API.PRINCIPAL, "/transacoes/registrar", { method: "POST", body: tx }),
  listarTransacoes: () => apiFetch(API.PRINCIPAL, "/transacoes/listar"),
  previsaoRapida: () => apiFetch(API.PRINCIPAL, "/ml/previsao"),
  calcularFiscal: () => apiFetch(API.PRINCIPAL, "/fiscal/calcular"),
};

/* ---------------- API de Machine Learning ---------------- */
const MLAPI = {
  treinar: (transacoes) =>
    apiFetch(API.ML, "/ml/treinar", { method: "POST", body: { transacoes } }),
  uploadCsv: (file, granularidade = "diaria") => {
    const form = new FormData();
    form.append("file", file);
    return apiFetch(API.ML, `/ml/upload-csv?granularidade=${granularidade}`, { method: "POST", body: form, isForm: true });
  },
  prever: (horizonte = 30) => apiFetch(API.ML, `/ml/prever?horizonte=${horizonte}`),
  metricas: () => apiFetch(API.ML, "/ml/metricas"),
  categorizar: (valor, data, tipo) =>
    apiFetch(API.ML, "/ml/categorizar", { method: "POST", body: { valor, data, tipo } }),
};

/* ---------------- API Fiscal ---------------- */
const FiscalAPI = {
  calcular: (transacoes, regime) =>
    apiFetch(API.FISCAL, "/fiscal/calcular", { method: "POST", body: { transacoes, regime } }),
  obrigacoes: () => apiFetch(API.FISCAL, "/fiscal/obrigacoes"),
  alertas: () => apiFetch(API.FISCAL, "/fiscal/alertas"),
};

/* ---------------- API de Alertas ---------------- */
const AlertaAPI = {
  listar: (categoria) => apiFetch(API.ALERTA, `/alertas/${categoria}`),
  limpar: (categoria) => apiFetch(API.ALERTA, `/alertas/${categoria}`, { method: "DELETE" }),
};
