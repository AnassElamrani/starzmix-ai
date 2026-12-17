from fastapi import FastAPI;
from app.agent.router.prompt import agentRouter
from app.core.config import ENV

docs_on = ENV != "production"

app = FastAPI(
    docs_url="/docs" if docs_on else None,
    redoc_url="/redoc" if docs_on else None,
    openapi_url="/openapi.json" if docs_on else None,
)

@app.get("/")
def __root():
    return {"response": "Hello"}

app.include_router(agentRouter)
