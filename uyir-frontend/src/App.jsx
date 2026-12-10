import { useEffect, useState } from "react";
import { AuthProvider, useAuth } from "./context/AuthContext";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Sidebar from "./components/Sidebar";
import ChatThread from "./components/ChatThread";
import MessageInput from "./components/MessageInput";
import SourcesPanel from "./components/SourcesPanel";
import { api } from "./api/client";
import "./App.css";

function ChatApp() {
  const { userId, username, logout, token } = useAuth();
  const [conversations, setConversations] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [sending, setSending] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  useEffect(() => {
    loadConversations();
  }, []);

  async function loadConversations() {
    try {
      const data = await api.listConversations(userId);
      const sorted = [...data].sort(
        (a, b) => new Date(b.created_at) - new Date(a.created_at)
      );
      setConversations(sorted);
    } catch (err) {
      console.error(err);
    }
  }

  async function handleSelectConversation(id) {
    setActiveId(id);
    setSidebarOpen(false);
    try {
      const data = await api.getMessages(id);
      setMessages(data);
    } catch (err) {
      console.error(err);
      setMessages([]);
    }
  }

  async function handleNewConversation() {
    try {
      const conv = await api.createConversation("New Conversation");
      setConversations((prev) => [conv, ...prev]);
      setActiveId(conv.id);
      setMessages([]);
      setSidebarOpen(false);
    } catch (err) {
      console.error(err);
    }
  }

  async function handleSend(text) {
    const userMsg = { role: "user", content: text, sources: [] };
    setMessages((prev) => [...prev, userMsg]);
    setSending(true);
    try {
      const data = await api.sendMessage(text, activeId);
      const assistantMsg = { role: "assistant", content: data.response, sources: data.sources };
      setMessages((prev) => [...prev, assistantMsg]);
      if (activeId && conversations.length) {
        loadConversations();
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content:
            err.status === 503
              ? "The assistant is temporarily unavailable. Please try again in a moment."
              : `Something went wrong: ${err.message}`,
          sources: [],
        },
      ]);
    } finally {
      setSending(false);
    }
  }

  const lastAssistantMsg = [...messages].reverse().find((m) => m.role === "assistant");

  return (
    <div className="app-layout">
      <button className="mobile-menu-btn" onClick={() => setSidebarOpen(!sidebarOpen)}>
        ☰
      </button>

      <Sidebar
        conversations={conversations}
        activeId={activeId}
        onSelect={handleSelectConversation}
        onNewConversation={handleNewConversation}
        username={username}
        onLogout={logout}
        isOpen={sidebarOpen}
      />

      <main className="chat-main">
        <ChatThread messages={messages} loading={sending} />
        <MessageInput onSend={handleSend} disabled={sending} />
      </main>

      <SourcesPanel sources={lastAssistantMsg?.sources} />
    </div>
  );
}

function AuthGate() {
  const { isAuthed } = useAuth();
  const [view, setView] = useState("login");

  if (isAuthed) return <ChatApp />;

  return view === "login" ? (
    <Login onSwitchToRegister={() => setView("register")} />
  ) : (
    <Register onSwitchToLogin={() => setView("login")} />
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AuthGate />
    </AuthProvider>
  );
}
