const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:5000";

function getToken() {
  return localStorage.getItem("uyir_token");
}

async function request(path, { method = "GET", body, auth = false } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) {
    const token = getToken();
    if (token) headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${BASE_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401 && auth) {
    localStorage.removeItem("uyir_token");
    localStorage.removeItem("uyir_user_id");
    localStorage.removeItem("uyir_username");
    window.location.href = "/login";
    throw new Error("Unauthorized");
  }

  let data = null;
  try {
    data = await res.json();
  } catch (e) {
    data = null;
  }

  if (!res.ok) {
    const message = (data && data.error) || `Request failed (${res.status})`;
    const err = new Error(message);
    err.status = res.status;
    throw err;
  }

  return data;
}

export const api = {
  register: (username, email, password) =>
    request("/api/auth/register", { method: "POST", body: { username, email, password } }),

  login: (email, password) =>
    request("/api/auth/login", { method: "POST", body: { email, password } }),

  createConversation: (title) =>
    request("/api/chat/conversations", { method: "POST", body: { title }, auth: true }),

  listConversations: (userId) =>
    request(`/api/chat/conversations/${userId}`, { auth: true }),

  getMessages: (conversationId) =>
    request(`/api/chat/conversations/${conversationId}/messages`, { auth: true }),

  sendMessage: (message, conversationId) =>
    request("/api/chat/message", {
      method: "POST",
      body: conversationId ? { message, conversation_id: conversationId } : { message },
      auth: true,
    }),
};
