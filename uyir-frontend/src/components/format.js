const LABELS = {
  healthcare_disease_dataset: "Healthcare Disease Knowledge",
  medical_intelligence_40k: "Medical Intelligence 40K",
  "medical_rag_corpus:medquad": "Medical RAG Corpus",
  "medical_rag_corpus:bioasq": "Medical RAG Corpus",
};

export function prettifySource(raw) {
  if (LABELS[raw]) return LABELS[raw];
  return raw
    .replace(/^medical_rag_corpus:/, "")
    .replace(/[_:]/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

export function relativeTime(isoString) {
  const date = new Date(isoString);
  const now = new Date();
  const isToday = date.toDateString() === now.toDateString();
  const yesterday = new Date(now);
  yesterday.setDate(now.getDate() - 1);
  const isYesterday = date.toDateString() === yesterday.toDateString();

  const time = date.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });

  if (isToday) return `Today, ${time}`;
  if (isYesterday) return `Yesterday, ${time}`;
  const dateStr = date.toLocaleDateString([], { month: "short", day: "numeric" });
  return `${dateStr}, ${time}`;
}
