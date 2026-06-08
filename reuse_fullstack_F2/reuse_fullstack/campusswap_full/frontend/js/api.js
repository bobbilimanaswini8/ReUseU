/* ============================================================
   api.js  — Centralised fetch wrapper for CampusSwap API
   All requests go to http://localhost:5000/api/...
   ============================================================ */

const API_BASE = "http://127.0.0.1:5000/api";

async function apiFetch(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    credentials: "include",
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const json = await res.json().catch(() => ({ success: false, message: "Server error." }));
  return { ok: res.ok, status: res.status, ...json };
}

const API = {
  // Auth
  studentLogin: (roll_no, password) =>
    apiFetch("/auth/student-login", { method: "POST", body: JSON.stringify({ roll_no, password }) }),

  adminLogin: (username, password) =>
    apiFetch("/auth/admin-login", { method: "POST", body: JSON.stringify({ username, password }) }),

  logout: () => apiFetch("/auth/logout", { method: "POST" }),

  me: () => apiFetch("/auth/me"),

  // Items
  getItems: (params = {}) => apiFetch("/items/?" + new URLSearchParams(params)),

  getMyItems: () => apiFetch("/items/mine"),

  addItem: (body) => apiFetch("/items/", { method: "POST", body: JSON.stringify(body) }),

  editItem: (id, body) => apiFetch(`/items/${id}`, { method: "PUT", body: JSON.stringify(body) }),

  notifySold: (id) => apiFetch(`/items/${id}/notify-sold`, { method: "POST" }),

  getStats: () => apiFetch("/items/stats"),

  // Admin
  adminSummary: () => apiFetch("/admin/summary"),

  adminGetItems: (params = {}) => apiFetch("/admin/items?" + new URLSearchParams(params)),

  adminEditItem: (id, body) => apiFetch(`/admin/items/${id}`, { method: "PUT", body: JSON.stringify(body) }),

  adminDeleteItem: (id) => apiFetch(`/admin/items/${id}`, { method: "DELETE" }),

  adminGetNotifications: () => apiFetch("/admin/notifications"),

  adminResolveNotification: (id, action) =>
    apiFetch(`/admin/notifications/${id}/resolve`, { method: "POST", body: JSON.stringify({ action }) }),

  adminGetUsers: () => apiFetch("/admin/users"),
};

/* ── Shared helpers ─────────────────────────────────────── */

function showToast(msg, type = "success") {
  const t = document.getElementById("toast");
  if (!t) return;
  t.textContent = msg;
  t.className = `show toast-${type}`;
  clearTimeout(t._timer);
  t._timer = setTimeout(() => { t.className = ""; }, 3200);
}

function openModal(id)  { document.getElementById(id)?.classList.add("open"); }
function closeModal(id) { document.getElementById(id)?.classList.remove("open"); }

document.addEventListener("click", e => {
  if (e.target.classList.contains("modal-overlay")) e.target.classList.remove("open");
});

function escHtml(str) {
  const d = document.createElement("div");
  d.textContent = str ?? "";
  return d.innerHTML;
}

function formatDate(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleString("en-IN", {
    day: "2-digit", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit"
  });
}

/* Redirect to login if session check fails */
async function requireAuth(role = "any") {
  const res = await API.me();
  if (!res.success) { window.location.href = "login.html"; return null; }
  if (role === "student" && res.data.role !== "student") { window.location.href = "login.html"; return null; }
  if (role === "admin"   && res.data.role !== "admin")   { window.location.href = "login.html"; return null; }
  return res.data;
}

async function doLogout() {
  await API.logout();
  window.location.href = "login.html";
}
