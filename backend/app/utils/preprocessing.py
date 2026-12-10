import re
import pandas as pd


def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ''
    text = text.strip()
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    return text.strip()


def deduplicate_rows(df: pd.DataFrame, subset_cols=None) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates(subset=subset_cols)
    print(f'Deduplicated: {before} -> {len(df)} rows')
    return df


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
    return df
