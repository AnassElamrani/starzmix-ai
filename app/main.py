from fastapi import FastAPI;
from app.agent.router.prompt import agentRouter

app = FastAPI()

@app.get("/")
def __root():
    return {"response": "Hello"}

app.include_router(agentRouter)
