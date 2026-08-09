/**
 * ui.js — Sidebar, toasts e utilitários de formatação compartilhados
 * entre todas as telas autenticadas.
 */

const NAV_ITEMS = [
  { href: "dashboard.html", label: "Visão geral", icon: "grid" },
  { href: "transacoes.html", label: "Lançamentos", icon: "list" },
  { href: "previsoes.html", label: "Previsões (ML)", icon: "trend" },
  { href: "fiscal.html", label: "Fiscal", icon: "receipt" },
  { href: "alertas.html", label: "Alertas", icon: "bell" },
];

const ICONS = {
  grid: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>',
  list: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M8 6h13M8 12h13M8 18h13" stroke-linecap="round"/><circle cx="3.5" cy="6" r="1.3" fill="currentColor" stroke="none"/><circle cx="3.5" cy="12" r="1.3" fill="currentColor" stroke="none"/><circle cx="3.5" cy="18" r="1.3" fill="currentColor" stroke="none"/></svg>',
  trend: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 17l6-6 4 4 8-9" stroke-linecap="round" stroke-linejoin="round"/><path d="M15 6h6v6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  receipt: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M6 3h12v18l-3-2-3 2-3-2-3 2V3z" stroke-linejoin="round"/><path d="M9 8h6M9 12h6" stroke-linecap="round"/></svg>',
  bell: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M18 8a6 6 0 10-12 0c0 7-3 9-3 9h18s-3-2-3-9" stroke-linecap="round" stroke-linejoin="round"/><path d="M13.7 21a2 2 0 01-3.4 0" stroke-linecap="round"/></svg>',
};

function renderSidebar(activeHref) {
  const mount = document.getElementById("sidebar-mount");
  if (!mount) return;

  const nome = localStorage.getItem("financia_nome") || getEmail() || "Usuário";
  const iniciais = nome
    .split(" ")
    .map((p) => p[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();

  mount.innerHTML = `
    <aside class="sidebar">
      <a href="dashboard.html" class="sidebar-brand">
        <img src="assets/logo.png" alt="FinancIA" />
        <span>FinancIA</span>
      </a>
      <nav class="nav-group">
        <span class="nav-label">Plataforma</span>
        ${NAV_ITEMS.map(
          (item) => `
          <a href="${item.href}" class="nav-item ${item.href === activeHref ? "active" : ""}">
            ${ICONS[item.icon]}
            <span>${item.label}</span>
          </a>`
        ).join("")}
      </nav>
      <div class="sidebar-footer">
        <div class="avatar">${iniciais}</div>
        <div class="user-meta">
          <strong>${nome}</strong>
          <small>${getEmail() || ""}</small>
        </div>
        <div class="logout-btn" id="logout-btn" title="Sair">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4M16 17l5-5-5-5M21 12H9" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
      </div>
    </aside>
  `;
  document.getElementById("logout-btn").addEventListener("click", logout);
}

function showToast(message, type = "success") {
  const existing = document.querySelector(".toast");
  if (existing) existing.remove();

  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span>${message}</span>`;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 4200);
}

function formatBRL(valor) {
  return new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" }).format(valor ?? 0);
}

function formatDate(iso) {
  if (!iso) return "—";
  const [y, m, d] = iso.split("-");
  return `${d}/${m}/${y}`;
}
