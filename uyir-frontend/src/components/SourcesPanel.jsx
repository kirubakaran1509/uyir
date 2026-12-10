import { prettifySource } from "./format";

export default function SourcesPanel({ sources }) {
  const unique = dedupeSources(sources || []);

  return (
    <aside className="sources-panel">
      <div className="panel-section">
        <h3>Trusted Sources</h3>
        {unique.length === 0 && <p className="muted-text">No sources yet — ask a question.</p>}
        {unique.map((s, idx) => (
          <div key={idx} className="source-card">
            {prettifySource(s.source)}
          </div>
        ))}
      </div>

      <div className="panel-section disclaimer-box">
        <h3>Safety Disclaimer</h3>
        <p>
          Uyir provides general medical information based on trusted datasets. It is for
          educational purposes only and is not a substitute for professional medical advice,
          diagnosis, or treatment. Please consult a qualified healthcare provider for
          personalized care.
        </p>
      </div>
    </aside>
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
