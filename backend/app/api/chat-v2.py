from app.core.auth import get_tenant_from_token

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
    model = resolve_model(config, tenant, body)

    try:
        result = await call_aoai(model, body)
        fallback = False
    except Exception as e:
        fallback_model = "gpt-5-mini"
        result = await call_aoai(fallback_model, body)
        fallback = True

    latency = int((time.time() - start) * 1000)

    print({
        "tenant": tenant,
        "model": model,
        "fallback": fallback,
        "latency_ms": latency,
        "tokens": result.get("usage", {})
    })

    return result