from typing import List, Dict


def chunk_record(record: Dict, source_name: str, max_chars: int = 800) -> List[Dict]:
    \"\"\"
    Converts one structured record (disease/symptom/QA row) into one or more
    text chunks, keeping related fields (e.g. causes + treatment) together
    where possible, and attaching source metadata for citation.
    \"\"\"
    text_parts = [f'{k}: {v}' for k, v in record.items() if v]
    full_text = '. '.join(text_parts)

    chunks = []
    if len(full_text) <= max_chars:
        chunks.append({'text': full_text, 'source': source_name, 'metadata': record})
    else:
        for i in range(0, len(full_text), max_chars):
            piece = full_text[i:i + max_chars]
            chunks.append({'text': piece, 'source': source_name, 'metadata': record})

    return chunks
