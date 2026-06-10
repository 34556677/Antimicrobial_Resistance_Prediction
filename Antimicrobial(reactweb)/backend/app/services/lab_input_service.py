import pandas as pd
import pdfplumber
import docx
import io
from app.utils.feature_schema import FEATURE_COLUMNS, NUMERIC_COLS


def empty_features():
    return {col: "" for col in FEATURE_COLUMNS}


def normalize_features(raw: dict):
    clean = {}
    for col in FEATURE_COLUMNS:
        val = raw.get(col, "")

        if col in NUMERIC_COLS:
            try:
                clean[col] = float(val)
            except:
                clean[col] = 0.0
        else:
            clean[col] = str(val) if val else "UNKNOWN"

    return clean


def parse_csv(file_bytes):
    df = pd.read_csv(io.BytesIO(file_bytes), low_memory=False)
    return {col: df[col].iloc[0] if col in df.columns else "" for col in FEATURE_COLUMNS}


def parse_pdf(file_bytes):
    extracted = empty_features()
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        text = "\n".join(page.extract_text() or "" for page in pdf.pages)

    for line in text.splitlines():
        for col in FEATURE_COLUMNS:
            if col.lower() in line.lower():
                parts = line.split(":")
                if len(parts) > 1:
                    extracted[col] = parts[-1].strip()

    return extracted


def parse_docx(file_bytes):
    extracted = empty_features()
    doc = docx.Document(io.BytesIO(file_bytes))

    for para in doc.paragraphs:
        for col in FEATURE_COLUMNS:
            if col.lower() in para.text.lower():
                parts = para.text.split(":")
                if len(parts) > 1:
                    extracted[col] = parts[-1].strip()

    return extracted
