import json
import os

STORE_PATH = "app/rag/docs.json"

def load_docs():
    if not os.path.exists(STORE_PATH):
        return []
    with open(STORE_PATH, "r") as f:
        content = f.read().strip()
        if not content:
            return []
        return json.loads(content)

def save_docs(docs):
    with open(STORE_PATH, "w") as f:
        json.dump(docs, f)

def add_doc(text, embedding, tenant):
    docs = load_docs()
    docs.append({
        "text": text,
        "embedding": embedding,
        "tenant": tenant
    })
    save_docs(docs)

def get_docs_by_tenant(tenant):
    return [d for d in load_docs() if d["tenant"] == tenant]