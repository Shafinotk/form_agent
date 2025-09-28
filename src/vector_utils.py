import os
import sqlite3
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

# ---------------------------
# DB path
# ---------------------------
EXTRACTED_DIR = "extracted"
os.makedirs(EXTRACTED_DIR, exist_ok=True)
DB_PATH = os.path.abspath(os.path.join(EXTRACTED_DIR, "forms.db"))

VECTOR_SIZE = 384  # MiniLM embedding size
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# ---------------------------
# Build FAISS index
# ---------------------------
def build_vector_index():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, field, value FROM forms")
        rows = cursor.fetchall()
    except sqlite3.OperationalError:
        # Table doesn't exist
        conn.close()
        return None, None, None, None
    conn.close()

    texts, ids = [], []
    for r in rows:
        if r[2] and isinstance(r[2], str):
            texts.append(f"{r[1]}: {r[2]}")
            ids.append(r[0])

    if not texts:
        return None, None, None, None

    embeddings = model.encode(texts, convert_to_numpy=True)
    index = faiss.IndexFlatL2(VECTOR_SIZE)
    index.add(embeddings)

    return index, embeddings, ids, texts

# ---------------------------
# Semantic search
# ---------------------------
def semantic_search(query, top_k=3):
    index, embeddings, ids, texts = build_vector_index()
    if index is None:
        return {"Error": "No data available for search."}

    query_vec = model.encode([query], convert_to_numpy=True)
    distances, indices = index.search(query_vec, top_k)

    results = []
    for i, idx in enumerate(indices[0]):
        if idx < len(texts):
            results.append({
                "form_id": ids[idx],
                "match_text": texts[idx],
                "distance": float(distances[0][i])
            })
    return results
