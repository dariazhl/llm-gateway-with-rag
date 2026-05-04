# Architecture

## v1 
UI → Backend → Model

Backend responsibilities:
- auth (stubbed)
- tenant resolution
- rate limiting
- routing
- audit (logs)

## Design principles
- stateless backend
- config-driven behavior
- model abstraction

![](diagrams/V1.png)

## Evolution to v2
- routing engine
- eval pipeline
- multi-provider

![](diagrams/V2.png)