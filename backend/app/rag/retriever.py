import numpy as np

def cosine(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def retrieve(query_emb, docs, k=3):
    scored = []

    for d in docs:
        score = cosine(query_emb, d["embedding"])
        scored.append({
            "text": d["text"],
            "score": score
        })

    scored.sort(key=lambda x: x["score"], reverse=True)

    return scored[:k]