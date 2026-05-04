from fastapi import APIRouter, Request, HTTPException
import time

from app.core.rate_limit import check
from app.core.routing import resolve_model
from app.adapters.aoai import call_aoai
from app.core.auth import get_tenant_from_token  

router = APIRouter()

@router.post("/v1/chat/completions")
@router.post("/chat/completions")
async def chat(req: Request):
    start = time.time() 
    body = await req.json()
    auth_header = req.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(401, "Missing Authorization header")
    
    token = auth_header.split(" ")[1]
    tenant = get_tenant_from_token(token)

    config = req.app.state.config
    model = resolve_model(config, tenant)

    try:
        result = await call_aoai(model, body)
        fallback = False
    except Exception as e:
        fallback_model = "gpt-4.1-mini"
        result = await call_aoai(fallback_model, body)
        fallback = True

    usage = result.get("usage", {})
    latency = int((time.time() - start) * 1000)

    print({
        "tenant": tenant,
        "model": model,
        "latency_ms": latency,
        "tokens": usage
    })

    print(f"[LOG] tenant={tenant} model={model}")

    return result

@router.get("/models")
async def get_models_root(req: Request):
    config = req.app.state.config
    return {
        "data": [{"id": m} for m in config["models"].values()]
    }