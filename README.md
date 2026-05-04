# Multi-Tenant LLM Gateway 

## Overview

This project implements a minimal LLM gateway on top of Azure OpenAI.

```
OpenWebUI → FastAPI Gateway → Azure OpenAI
```

The gateway centralizes all model access and enforces:

* JWT-based tenant isolation
* rate limiting
* model routing 
* logging (latency, token usage)

---

## Problem

Direct UI → LLM integration does not scale:

* no tenant isolation
* no cost control
* no observability
* no flexibility in model selection

![](docs/diagrams/V0.png)
---

## Solution

Introduce a **mediating control layer** that:

* decouples UI from model providers
* enforces per-tenant policies
* enables routing and fallback strategies
* provides a foundation for evaluation-driven systems

![](docs/diagrams/V1.png)
---

## Architecture

See `docs/architecture.md`

**Request flow:**

1. UI sends request with JWT
2. Gateway verifies token → resolves tenant
3. Routing layer selects model
4. Request sent to Azure OpenAI
5. Response logged and returned

---

## Features (v1)

* **Tenant isolation** via JWT (`tenant` claim)
* **Model routing** per tenant 
* **Basic rate limiting**
* **Observability**
* **RAG** (per-tenant retrieval-augmented generation)

---

## RAG

RAG allows the gateway to inject relevant context from a private knowledge base into each request before it reaches the model. 

**How it works:**

```
User message → embed → cosine similarity → top-k docs → system prompt → model
```

1. The user's last message is embedded using `text-embedding-3-small`
2. The embedding is compared against all stored docs for that tenant using cosine similarity
3. If the top match exceeds a relevance threshold (score > 0.75), the top 3 docs are injected as a system message
4. The augmented request is forwarded to the model

RAG is configured per tenant in `config.yaml`:

```yaml
tenants:
  client-a:
    role: flagship
    rag: true
  client-b:
    role: mini
    rag: false
```

**Seeding the knowledge base:**

Docs are embedded offline and stored in `backend/app/rag/docs.json`. To seed:

```bash
docker compose exec backend python3 -m app.rag.seed
```

`seed.py` defines the documents, calls the Azure embedding deployment for each one, and persists the text + vector + tenant to the JSON store:

```python
docs = [
    "Project Z uses protocol ALPHA-739",
    "The internal codename for system X is ORBITAL-DELTA",
    "Project Y uses the alias BLUE-TIGER-91"
]

for d in docs:
    emb = embed(d, config)
    add_doc(d, emb, tenant="client-a")
```

**Relevant files:**

| File | Role |
|------|------|
| `app/rag/seed.py` | Embeds documents and writes them to the store |
| `app/rag/embed.py` | Calls Azure `text-embedding-3-small` |
| `app/rag/store.py` | Reads/writes `docs.json` |
| `app/rag/retriever.py` | Cosine similarity ranking |
| `app/api/chat.py` | Orchestrates RAG per request |

![](docs/diagrams/demo-rag.png)
---

## Run

```bash
cp .env.example .env
docker-compose up --build
```

Open:

```
http://localhost:3001
```

---
![](docs/diagrams/demo.png)
---

## Example JWT

```json
{
  "tenant": "client-a"
}
```
To generate a JWT token
Used for:

* tenant resolution
* access control

---

## Trade-offs

* in-memory rate limiting (not distributed)
* static config (no dynamic policy engine)
* JSON-based vector store (no vector DB)
* shared-secret JWT (no JWKS / external IdP)

These keep v1 focused on **core control-plane behavior**.

---

## Terraform (Infra as Code)

The `infra/` module provisions:

* Azure Resource Group
* Azure OpenAI resource
* model deployment

```bash
cd infra
terraform init
terraform apply
```

---

## Next Steps (v2)

* LLM evals
* multi-provider support (OpenAI / Anthropic / local)
* distributed rate limiting (Redis)
* external identity provider (Auth0 / Entra ID)
* vector database integration (e.g. FAISS / Azure AI Search)

![](docs/diagrams/V2.png)
---

## Summary

This project demonstrates how to move from:

```
UI → LLM
```

to:

```
UI → Control Plane → LLM
```

This shift demostrates how to enable governance, scalability, and extensibility in real-world AI systems.

