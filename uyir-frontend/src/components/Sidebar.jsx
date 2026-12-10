import { relativeTime } from "./format";

export default function Sidebar({
  conversations,
  activeId,
  onSelect,
  onNewConversation,
  username,
  onLogout,
  isOpen,
}) {
  return (
    <aside className={`sidebar ${isOpen ? "sidebar-open" : ""}`}>
      <button className="new-convo-btn" onClick={onNewConversation}>
        + New Conversation
      </button>

      <div className="convo-list-label">Conversations</div>
      <div className="convo-list">
        {conversations.length === 0 && (
          <div className="convo-empty">No conversations yet</div>
        )}
        {conversations.map((c) => (
          <div
            key={c.id}
            className={`convo-item ${c.id === activeId ? "convo-active" : ""}`}
            onClick={() => onSelect(c.id)}
          >
            <div className="convo-title">{c.title}</div>
            <div className="convo-time">{relativeTime(c.created_at)}</div>
          </div>
        ))}
      </div>

      <div className="sidebar-footer">
        <span className="sidebar-username">{username}</span>
        <button className="logout-btn" onClick={onLogout}>
          Log out
        </button>
      </div>
    </aside>
  );
}
