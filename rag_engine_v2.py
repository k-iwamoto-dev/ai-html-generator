import re
import numpy as np
from google import genai

def _local_char_ngram_embed(texts: list[str], dim: int = 512) -> np.ndarray:
    """APIのEmbeddingモデルが利用できない環境でも確実に動作するローカル文字N-gramベクトル化"""
    vecs = np.zeros((len(texts), dim), dtype=np.float32)
    for i, text in enumerate(texts):
        clean = re.sub(r'\s+', ' ', text)
        for n in (1, 2, 3):
            for j in range(max(1, len(clean) - n + 1)):
                ngram = clean[j:j+n]
                idx = hash(ngram) % dim
                vecs[i, idx] += 1.0
        norm = np.linalg.norm(vecs[i])
        if norm > 0:
            vecs[i] /= norm
    return vecs

def build_module_vectorstore(modules_md_path: str, api_key: str):
    """modules.mdを見出し単位（## MOD-）で構造化分割し、ベクトルインデックスを構築する"""
    with open(modules_md_path, "r", encoding="utf-8") as f:
        markdown_text = f.read()

    raw_chunks = re.split(r'(?=^##\s+)', markdown_text, flags=re.MULTILINE)
    module_docs = []
    for chunk in raw_chunks:
        chunk = chunk.strip()
        if chunk.startswith("## "):
            first_line = chunk.splitlines()[0].replace("## ", "").strip()
            module_docs.append({
                "module_header": first_line,
                "page_content": chunk
            })

    texts = [doc["page_content"] for doc in module_docs]
    client = genai.Client(api_key=api_key)

    embed_mode = "local-ngram"
    vectors = None
    for model_name in ["models/gemini-embedding-001", "gemini-embedding-001", "models/embedding-001"]:
        try:
            res = client.models.embed_content(model=model_name, contents=texts)
            vectors = np.array([e.values for e in res.embeddings], dtype=np.float32)
            embed_mode = model_name
            break
        except Exception:
            continue

    if vectors is None:
        vectors = _local_char_ngram_embed(texts)

    vector_index = {
        "docs": module_docs,
        "vectors": vectors,
        "api_key": api_key,
        "embed_mode": embed_mode
    }
    return vector_index, len(module_docs)

def retrieve_candidate_modules(vector_index, section_query: str, k: int = 3):
    """抽出したセクションのレイアウト特徴から、適合するモジュール上位k件を類似度スコア付きで検索"""
    docs = vector_index["docs"]
    vectors = vector_index["vectors"]
    embed_mode = vector_index["embed_mode"]

    if embed_mode != "local-ngram":
        client = genai.Client(api_key=vector_index["api_key"])
        q_res = client.models.embed_content(model=embed_mode, contents=section_query)
        query_vec = np.array(q_res.embeddings[0].values, dtype=np.float32)
    else:
        query_vec = _local_char_ngram_embed([section_query])[0]

    norms = np.linalg.norm(vectors, axis=1) * np.linalg.norm(query_vec)
    similarities = np.dot(vectors, query_vec) / np.maximum(norms, 1e-10)
    top_indices = np.argsort(similarities)[::-1][:k]

    matched_texts = []
    search_logs = []

    for rank, idx in enumerate(top_indices, start=1):
        doc = docs[idx]
        score = float(similarities[idx])
        matched_texts.append(doc["page_content"])
        search_logs.append({
            "rank": rank,
            "module": doc["module_header"],
            "similarity_score": round(score, 4),
            "engine": embed_mode
        })

    combined_candidates = "\n\n---\n\n".join(matched_texts)
    return combined_candidates, search_logs
