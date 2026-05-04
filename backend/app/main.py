from fastapi import FastAPI
from app.core.config import load_config
from app.api.chat import router

app = FastAPI(title="v1")

@app.on_event("startup")
def startup():
    app.state.config = load_config()

app.include_router(router)