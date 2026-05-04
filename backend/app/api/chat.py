from fastapi import APIRouter, Request, HTTPException
import time

from app.core.rate_limit import check
from app.core.routing import resolve_model
from app.adapters.aoai import call_aoai
from app.core.auth import get_tenant_from_token  
from app.rag.embed import embed
from app.rag.store import get_docs_by_tenant
from app.rag.retriever import retrieve

router = APIRouter()

@router.post("/v1/chat/completions")
@router.post("/chat/completions")
async def chat(req: Request):
    start = time.time()
    body = await req.json()

    # auth 
    auth_header = req.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(401, "Missing Authorization header")

    token = auth_header.replace("Bearer ", "").strip()
    tenant = get_tenant_from_token(token)

    # rate limit 
    if not check(tenant):
        raise HTTPException(429, "Rate limit exceeded")

    # config 
    config = req.app.state.config
    model = resolve_model(config, tenant)

    #  validate input
    if "messages" not in body or not body["messages"]:
        raise HTTPException(400, "Invalid messages format")

    user_msg = body["messages"][-1]["content"]

    #  RAG 
    top_docs = []
    rag_applied = False

    if config["tenants"][tenant].get("rag"):
        query_emb = embed(user_msg, config)

        docs = get_docs_by_tenant(tenant)
        top_docs = retrieve(query_emb, docs, k=3)

        if top_docs and top_docs[0].get("score", 0) > 0.6:
            context = "\n".join([d["text"] for d in top_docs])

            body["messages"] = [
                {
                    "role": "system",
                    "content": f"Answer strictly using this context:\n{context}"
                }
            ] + body["messages"]

            rag_applied = True

    # model call 
    try:
        result = await call_aoai(model, body)
    except Exception:
        fallback_model = config["models"]["mini"]
        result = await call_aoai(fallback_model, body)

    # logging RAG answers
    is_internal = user_msg.strip().startswith("### Task:")
    if rag_applied and not is_internal:
        print({
            "type": "RAG",
            "tenant": tenant,
            "model": model,
            "docs_retrieved": len(top_docs),
            "top_doc": top_docs[0]["text"][:80],
            "latency_ms": int((time.time() - start) * 1000),
            "top_score": round(top_docs[0].get("score", 0), 4),
            "tokens": result.get("usage", {})
        })

    return result

@router.get("/models")
async def get_models_root(req: Request):
    config = req.app.state.config
    return {
        "data": [{"id": m} for m in config["models"].values()]
    }