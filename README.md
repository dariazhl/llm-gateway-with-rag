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

* evaluation-driven routing (LLM evals)
* multi-provider support (OpenAI / Anthropic / local)
* distributed rate limiting (Redis)
* external identity provider (Auth0 / Entra ID)
* vector database integration (e.g. FAISS / Azure AI Search)
* RAG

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

