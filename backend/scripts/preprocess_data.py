import os
import re
import json
import pandas as pd

RAW_DIR = os.path.join('data', 'raw')
CHUNKS_DIR = os.path.join('data', 'chunks')
MAX_CHARS = 800

# Only include these dataset-2 sources (excludes MedMCQA exam questions by default)
INCLUDED_SOURCES = {'medquad', 'bioasq', 'kaggle'}


def clean_text(text):
    if not isinstance(text, str):
        return ''
    text = text.replace('\r\n', ' ').replace('\r', ' ').replace('\n', ' ')
    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)  # fix scraped-word collisions e.g. 'theAVnode'
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def split_long_text(text, max_chars=MAX_CHARS):
    if len(text) <= max_chars:
        return [text]
    return [text[i:i + max_chars] for i in range(0, len(text), max_chars)]


# --- Dataset 1: Healthcare Disease Knowledge (one chunk per section per disease) ---
def process_disease_dataset(folder_path):
    path = os.path.join(folder_path, 'healthcare_disease_dataset.csv')
    df = pd.read_csv(path)

    sections = [
        'Overview', 'Symptoms', 'When to see a doctor', 'Causes', 'Risk factors',
        'Complications', 'Prevention', 'Diagnosis', 'Treatment',
        'Coping and support', 'Preparing for your appointment', 'Lifestyle and home remedies'
    ]

    chunks = []
    for _, row in df.iterrows():
        disease = clean_text(row.get('disease', ''))
        if not disease:
            continue
        for section in sections:
            raw_val = row.get(section)
            if pd.isna(raw_val) or not str(raw_val).strip():
                continue
            section_text = clean_text(str(raw_val))
            for piece in split_long_text(section_text):
                chunks.append({
                    'text': f'{disease} - {section}: {piece}',
                    'source': 'healthcare_disease_dataset',
                    'metadata': {'disease': disease, 'section': section}
                })
    print(f'Dataset 1 (disease knowledge): {len(chunks)} chunks from {len(df)} diseases')
    return chunks


# --- Dataset 2: Medical RAG Corpus (pre-extracted text, filtered by source) ---
def process_rag_corpus(folder_path):
    path = os.path.join(folder_path, 'final_corpus.pkl')
    df = pd.read_pickle(path)

    df = df[df['source'].isin(INCLUDED_SOURCES)]
    print(f'Dataset 2 (RAG corpus): filtered to {len(df)} rows from sources {INCLUDED_SOURCES}')

    chunks = []
    for _, row in df.iterrows():
        text = clean_text(str(row.get('text', '')))
        if not text:
            continue
        for piece in split_long_text(text):
            chunks.append({
                'text': piece,
                'source': 'medical_rag_corpus:' + str(row.get('source', 'unknown')),
                'metadata': {
                    'doc_id': str(row.get('doc_id', '')),
                    'title': row.get('title', ''),
                    'category': row.get('category', '')
                }
            })
    print(f'Dataset 2 (RAG corpus): {len(chunks)} chunks')
    return chunks


# --- Dataset 3: Medical Intelligence 40K (QA pairs) ---
def process_medical_intelligence(folder_path):
    path = os.path.join(folder_path, 'Medical_Intelligence_Dataset.csv')
    df = pd.read_csv(path)
    df = df.drop_duplicates(subset=['input', 'output'])

    chunks = []
    for _, row in df.iterrows():
        question = clean_text(str(row.get('input', '')))
        answer = clean_text(str(row.get('output', '')))
        if not question or not answer:
            continue
        text = f'Q: {question}\nA: {answer}'
        for piece in split_long_text(text):
            chunks.append({
                'text': piece,
                'source': 'medical_intelligence_40k',
                'metadata': {'question': question}
            })
    print(f'Dataset 3 (medical intelligence QA): {len(chunks)} chunks from {len(df)} rows')
    return chunks


def main():
    os.makedirs(CHUNKS_DIR, exist_ok=True)
    all_chunks = []

    all_chunks += process_disease_dataset(os.path.join(RAW_DIR, '01_Healthcare_Disease_Knowledge'))
    all_chunks += process_rag_corpus(os.path.join(RAW_DIR, '02_Medical_RAG_Corpus'))
    all_chunks += process_medical_intelligence(os.path.join(RAW_DIR, '03_Medical_Intelligence_40K'))

    out_path = os.path.join(CHUNKS_DIR, 'all_chunks.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)

    print(f'TOTAL: {len(all_chunks)} chunks written to {out_path}')


if __name__ == '__main__':
    main()
