import { prettifySource } from "./format";

export default function ChatThread({ messages, loading }) {
  if (messages.length === 0 && !loading) {
    return (
      <div className="empty-state">
        <h2>Hello!</h2>
        <p>Ask me about symptoms, diseases, medicines, treatments and healthy living.</p>
      </div>
    );
  }

  return (
    <div className="chat-thread">
      {messages.map((m, i) => (
        <div key={i} className={`msg-row ${m.role === "user" ? "msg-user" : "msg-assistant"}`}>
          <div className="msg-bubble">
            <div className="msg-content">{m.content}</div>
            {m.sources && m.sources.length > 0 && (
              <div className="source-pills">
                {dedupeSources(m.sources).map((s, idx) => (
                  <span key={idx} className="source-pill">
                    {prettifySource(s.source)}
                  </span>
                ))}
              </div>
            )}
          </div>
        </div>
      ))}
      {loading && (
        <div className="msg-row msg-assistant">
          <div className="msg-bubble typing-indicator">
            <span></span><span></span><span></span>
          </div>
        </div>
      )}
    </div>
  );
}

function dedupeSources(sources) {
  const seen = new Set();
  const result = [];
  for (const s of sources) {
    if (!seen.has(s.source)) {
      seen.add(s.source);
      result.push(s);
    }
  }
  return result;
}
