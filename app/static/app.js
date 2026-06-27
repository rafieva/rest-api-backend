// ---------------------------------------------------------------------------
// Front-end logic for the rest-api-backend demo.
//
// This talks to the same Flask API you tested with curl, using the browser's
// built-in fetch(). The JWT returned by /auth/login is saved in localStorage
// and sent as `Authorization: Bearer <token>` on every protected request.
// ---------------------------------------------------------------------------

const TOKEN_KEY = "rab_token";
const getToken = () => localStorage.getItem(TOKEN_KEY);
const setToken = (t) => localStorage.setItem(TOKEN_KEY, t);
const clearToken = () => localStorage.removeItem(TOKEN_KEY);

// --- tiny helpers ----------------------------------------------------------

const $ = (sel) => document.querySelector(sel);

function showMessage(text, kind = "ok") {
  const el = $("#message");
  el.textContent = text;
  el.className = `message message--${kind}`;
  el.hidden = false;
}

function clearMessage() {
  $("#message").hidden = true;
}

/**
 * Wrapper around fetch() that:
 *  - sends/receives JSON,
 *  - attaches the auth token when we have one,
 *  - throws the API's {"error": "..."} message on non-2xx responses.
 */
async function api(path, { method = "GET", body, auth = false } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth && getToken()) headers["Authorization"] = `Bearer ${getToken()}`;

  const res = await fetch(path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || `Request failed (HTTP ${res.status})`);
  }
  return data;
}

// --- view switching --------------------------------------------------------

function render() {
  const loggedIn = !!getToken();
  $("#auth-view").hidden = loggedIn;
  $("#app-view").hidden = !loggedIn;
  if (loggedIn) {
    loadProfile();
    loadItems();
  }
}

// --- health badge ----------------------------------------------------------

async function checkHealth() {
  const badge = $("#health-badge");
  try {
    await api("/health");
    badge.textContent = "API: ok";
    badge.className = "badge badge--ok";
  } catch {
    badge.textContent = "API: down";
    badge.className = "badge badge--down";
  }
}

// --- auth ------------------------------------------------------------------

$("#register-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  clearMessage();
  const f = e.target;
  try {
    await api("/auth/register", {
      method: "POST",
      body: {
        username: f.username.value.trim(),
        email: f.email.value.trim(),
        password: f.password.value,
      },
    });
    showMessage("Account created! You can log in now.", "ok");
    f.reset();
  } catch (err) {
    showMessage(err.message, "error");
  }
});

$("#login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  clearMessage();
  const f = e.target;
  try {
    const data = await api("/auth/login", {
      method: "POST",
      body: { email: f.email.value.trim(), password: f.password.value },
    });
    setToken(data.access_token);
    showMessage(`Welcome back, ${data.user.username}!`, "ok");
    f.reset();
    render();
  } catch (err) {
    showMessage(err.message, "error");
  }
});

$("#logout-btn").addEventListener("click", () => {
  clearToken();
  clearMessage();
  render();
});

// --- profile + items -------------------------------------------------------

async function loadProfile() {
  try {
    const data = await api("/api/profile", { auth: true });
    $("#profile-box").textContent = JSON.stringify(data.user, null, 2);
  } catch (err) {
    // Token expired or invalid -> bounce back to the login screen.
    showMessage(`${err.message} — please log in again.`, "error");
    clearToken();
    render();
  }
}

async function loadItems() {
  try {
    const data = await api("/api/items", { auth: true });
    const list = $("#items-list");
    list.innerHTML = "";
    $("#items-empty").hidden = data.items.length > 0;
    for (const item of data.items) {
      const li = document.createElement("li");
      const desc = item.description ? ` — ${item.description}` : "";
      li.innerHTML =
        `<strong>${escapeHtml(item.name)}</strong>` +
        `<span class="meta">#${item.id}${escapeHtml(desc)}</span>`;
      list.appendChild(li);
    }
  } catch (err) {
    showMessage(err.message, "error");
  }
}

$("#item-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  clearMessage();
  const f = e.target;
  try {
    await api("/api/items", {
      method: "POST",
      auth: true,
      body: {
        name: f.name.value.trim(),
        description: f.description.value.trim(),
      },
    });
    showMessage("Item added.", "ok");
    f.reset();
    loadItems();
  } catch (err) {
    showMessage(err.message, "error");
  }
});

$("#refresh-btn").addEventListener("click", loadItems);

// Escape user-provided text before inserting it into the DOM (prevents XSS).
function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

// --- boot ------------------------------------------------------------------

checkHealth();
render();
