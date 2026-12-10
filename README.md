# Uyir — Medical RAG Chatbot

A retrieval-augmented medical question-answering chatbot. User questions are embedded, matched against a FAISS index built from three medical datasets, filtered for relevance and safety, then answered by a locally-hosted LLM grounded in the retrieved passages.

##Demo


https://github.com/user-attachments/assets/68541f1a-03df-4a70-b014-f8c9c3c54a16





## Project Background


Uyir ("life" in Tamil) is an independent project built to explore retrieval-augmented generation for a domain — medicine — where hallucination has real consequences. Rather than letting an LLM answer from parametric memory, every response is grounded in passages retrieved from a curated corpus of medical Q&A data, and queries that don't match anything in the corpus closely enough are refused rather than guessed at.

The system handles common real-world input problems directly: misspelled medical terms (via a corpus-aware spell corrector), duplicate chunks across overlapping datasets (via dedup), and unsafe or off-topic queries (via a dedicated safety layer) — rather than relying on the LLM alone to catch them.

## Port / Links

| Service | URL |
|---|---|
| Frontend (dev) | `http://localhost:5173` |
| Backend API (dev) | `http://localhost:5000` |
| Ollama | `http://localhost:11434` |
| Deployed frontend | https://github.com/kirubakaran1509/uyir|
| Deployed backend | https://github.com/kirubakaran1509/uyir |

## Dataset

### Processed chunk data (ready to use)

These are the cleaned, chunked, deduplicated chunks actually used to build the FAISS index for this project (~123,000 chunks total).

| File | Purpose | Link |
|---|---|---|
| `backend/data/chunks/` | Cleaned, chunked, deduplicated text ready for embedding |https://github.com/kirubakaran1509/uyir |
| `backend/embeddings/faiss_index/index.faiss` | Prebuilt FAISS index (~123K vectors) | [repo link](https://github.com/kirubakaran1509/uyir/blob/main/backend/embeddings/faiss_index/index.faiss) |
| `backend/embeddings/faiss_index/metadata.pkl` | Chunk-to-source metadata for the index above | https://github.com/kirubakaran1509/uyir |

> Note: your `Project Structure` below marks `data/chunks/` as gitignored — if you want the first row above to actually link somewhere, either stop ignoring that folder and push it (with Git LFS if large), or delete that row and say the chunks are regenerated locally via `preprocess_data.py` instead.

### Raw source datasets

| | |
|---|---|
| **Sources** | 3 Hugging Face datasets, combined |
| **Types** | Disease/condition Q&A, symptom descriptions, patient-style questions |
| **Core domains** | General disease knowledge, symptoms, treatments, patient Q&A (MedQuAD, BioASQ) |
| **Scale** | ~123,000 chunks after cleaning, dedup, and chunking |

| # | Dataset | Contents | License | Size | Direct link |
|---|---|---|---|---|---|
| 1 | Healthcare Disease Knowledge | Structured disease → symptom, cause, risk-factor, prevention, diagnosis, treatment and lifestyle records | CC BY 4.0 | 687 records · 4.63 MB | [huggingface.co/datasets/harmesh95/healthcare-disease-knowledge](https://huggingface.co/datasets/harmesh95/healthcare-disease-knowledge) |
| 2 | Medical RAG Corpus | Combined MedMCQA + MedQuAD + BioASQ Task B + supplementary Kaggle Q&A, with precomputed dense embeddings and BM25 tokenized data | MIT | 216,102 records · 1.13 GB | https://huggingface.co/datasets/Sagarika-Singh-99/medical-rag-corpus/resolve/main/dense_embeddings.pt?utm_source=chatgpt.com |
| 3 | Medical Intelligence 40K | Disease descriptions, symptoms, causes, treatment info, medical Q&A pairs, patient-doctor dialogues | Apache 2.0 | 40,443 rows | [huggingface.co/datasets/huzaifa525/Medical_Intelligence_Dataset_40k_Rows_of_Disease_Info_Treatments_and_Medical_QA](https://huggingface.co/datasets/huzaifa525/Medical_Intelligence_Dataset_40k_Rows_of_Disease_Info_Treatments_and_Medical_QA) |

**Important notes:**
- These are community-hosted datasets, not original clinical research datasets. Check each dataset's license before redistribution.
- Dataset 2's precomputed embeddings (if used) come from MedCPT and are not interchangeable with the MiniLM embeddings used elsewhere in this project — Uyir re-embeds with its own `all-MiniLM-L6-v2` model rather than relying on them.
- The chatbot is for educational medical information only — not diagnosis or prescribing.

**Model features included:**
- `sentence-transformers` (MiniLM) for query/document embedding, normalized for cosine similarity
- FAISS flat index over ~123K vectors
- Relevance threshold (0.65) to refuse out-of-corpus questions
- Corpus-aware spell correction (SymSpell, vocabulary built from the corpus itself, so medical terms aren't "corrected" into generic English words)
- Result deduplication across overlapping source datasets
- Safety layer (regex-based) to block unsafe query patterns
- Ollama + Qwen 2.5 (3B) for grounded, local LLM generation
- JWT-based auth; MySQL for user accounts and chat history

## Installation & Setup

### 1. Clone the repo
```powershell
git clone https://github.com/kirubakaran1509/uyir.git
cd uyir
```

### 2. Install dependencies
```powershell
# Backend
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd ..\uyir-frontend
npm install
```

### 3. Configure environment variables
Copy the example file and fill in real values — never commit the real `.env`:
```powershell
cd ..\backend
copy .env.example .env
```
```
SECRET_KEY=<long random string>
JWT_SECRET=<a different long random string>
DATABASE_URL=mysql+pymysql://<user>:<password>@localhost:3306/medchat
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:3b
RELEVANCE_THRESHOLD=0.65
```
Frontend `.env` (`uyir-frontend\.env`):
```
VITE_API_BASE_URL=http://127.0.0.1:5000
```

### 4. Pull the LLM model
```powershell
ollama pull qwen2.5:3b
```

### 5. Build the index (first run only, or after changing the datasets)
```powershell
cd backend
python scripts\preprocess_data.py
python scripts\build_index.py
```

### 6. Run the application
```powershell
# Terminal 1 — backend
cd backend
python run.py

# Terminal 2 — frontend
cd uyir-frontend
npm run dev
```

### 7. Open
Navigate to `http://localhost:5173`, register an account, and start asking questions.

## Sample Input / Output

| Query | Top retrieved source | Similarity | Served? |
|---|---|---|---|
| "what are the symptoms of asthma" | Medical Intelligence 40K | 0.748 | Yes |
| "what are the sympotomes of lung cancer" (typo) | Medical Intelligence 40K | 0.865 *(after spell correction)* | Yes |
| "what are the symptoms of internal hermorrhoids" (typo) | Medical Intelligence 40K | 0.734 *(after spell correction)* | Yes |
| "what's the capital of France" | — | below threshold | No — refused as out-of-domain |

Example response shape:
```json
{
  "answer": "Common signs and symptoms of asthma include coughing, wheezing, ...",
  "sources": [
    {"source": "medical_intelligence_40k", "similarity": 0.748}
  ]
}
```

## Architecture / Workflow

<!-- PASTE uyir_arch.jpeg HERE (th<img width="1600" height="900" alt="uyir_arch" src="https://github.com/user-attachments/assets/c01ef96b-c027-4d01-b50d-457bfdd65eff" />
e architecture diagram) -->

**Workflow stages:**
1. **Auth** — user registers/logs in; JWT issued and stored client-side.
2. **Query intake** — message hits `/api/chat/message`.
3. **Safety check** — regex-based filter blocks unsafe query patterns before any retrieval happens.
4. **Spell correction** — query tokens are corrected against a vocabulary built from the corpus itself (so real medical terms are never "fixed" into something else).
5. **Embedding** — corrected query is embedded with the same MiniLM model used to build the index.
6. **Retrieval** — FAISS returns the nearest chunks by cosine similarity; duplicate chunks across datasets are removed.
7. **Relevance gate** — if the top similarity is below 0.65, the system refuses rather than guesses.
8. **Generation** — Ollama (Qwen 2.5 3B) generates an answer grounded only in the retrieved passages.
9. **Response** — answer plus cited sources and scores returned to the frontend and rendered in the chat UI.


## Concepts & Sources

- **Retrieval-Augmented Generation (RAG):** grounding LLM output in retrieved documents rather than parametric memory, to reduce hallucination.
- **Cosine similarity over normalized embeddings:** used as the relevance signal for both ranking and the accept/refuse threshold.
- **SymSpell:** edit-distance spelling correction, chosen for speed over a full dictionary lookup, and built from the project's own corpus rather than general English to avoid "correcting" valid medical terms.

## Result Analysis

### Spell correction impact

<!-- PASTE uyir_res1(reposne time)<img width="550" height="140" alt="uyir_res1(reposne time)" src="https://github.com/user-attachments/assets/df38eb67-8260-4399-93cf-b058aa05cc5b" />
.jpeg HERE -->

Spell correction was the single largest lever on retrieval quality. Four representative queries, tested before and after enabling corpus-aware correction. Three of four queries moved from below the 0.65 relevance threshold to comfortably above it once corrected. The clean control query ("symptoms of asthma") was unaffected, confirming the corrector doesn't alter already-correct input.

### Query response time

<!-- PASTE uyir_res2(reposne time).jpeg HERE -<img width="652" height="213" alt="uyir_res2(hhtp request time)" src="https://github.com/user-attachments/assets/10bfc138-149c-41d8-a9a8-fa92aa04d3f0" />
->

Measured on the developer's own machine (local Ollama inference, no GPU acceleration assumed). "Cold" means the first call since server start; the spell-correction vocabulary is built once from all ~123K chunks and cached in memory afterward.

**In-process stages** (spell correction, embedding, FAISS search — isolated, no LLM):

| Stage | Time |
|---|---|
| Spell correction (cold — builds vocabulary from corpus) | 11,038.6 ms |
| Spell correction only (warm) | 4.0 ms |
| Embedding + FAISS search only | 26.9 ms |
| Full `retrieve()` — correction + search + dedupe (warm) | 30.7 ms |

**End-to-end** (full HTTP round trip through Flask, including Ollama/Qwen 2.5 3B generation):

| Request | Time |
|---|---|
| Cold (first request after server start) | 10.33 s |
| Warm (clean query) | 4.48 s |
| Warm (query with a typo) | 3.70 s |

**Takeaways:**
- Retrieval itself (embedding + FAISS + correction) is fast — low tens of milliseconds once warm. It is not the bottleneck.
- The LLM generation step (local Qwen 2.5 3B via Ollama) dominates end-to-end time, accounting for roughly 3.5–4.5 seconds of the ~4 second warm-request total.
- The first request after a server restart is noticeably slower (~10 s vs ~4 s) because the spell-correction vocabulary is built from the full corpus on first use. This could be moved to server startup (eager-load instead of lazy-load) if the cold-start delay matters for deployment.

Reproduce with:
```python
import time
start = time.time()
# call retrieve(query) or hit the /api/chat/message endpoint
print(time.time() - start)
```

## Project Structure

```
rag/
├── backend/
│   ├── app/
│   │   ├── routes/          # auth.py, chat.py
│   │   ├── services/        # embedding, retrieval, llm, safety, spell correction
│   │   ├── models/          # SQLAlchemy models
│   │   └── utils/           # chunking, preprocessing, auth decorator
│   ├── scripts/              # preprocess_data.py, build_index.py
│   ├── data/
│   │   ├── raw/              # source datasets (gitignored)
│   │   └── chunks/           # cleaned chunks (gitignored)
│   ├── embeddings/
│   │   └── faiss_index/      # FAISS index + metadata
│   ├── tests/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── requirements.txt
└── uyir-frontend/
    ├── src/
    │   ├── pages/             # Login, Register
    │   ├── components/        # ChatThread, MessageInput, Sidebar, SourcesPanel
    │   ├── context/           # AuthContext
    │   └── api/                # client.js
    └── package.json
```
