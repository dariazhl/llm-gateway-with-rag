# populate RAG knowledge base with embeddings
from app.rag.embed import embed
from app.rag.store import add_doc
from app.core.config import load_config

config = load_config()

docs = [
    "Project Z uses protocol ALPHA-739",
    "The internal codename for system X is ORBITAL-DELTA",
    "Project Y uses the alias BLUE-TIGER-91"
]

for d in docs:
    print("Embedding:", d)
    emb = embed(d, config)
    add_doc(d, emb, tenant="client-a")

print("Seeded")