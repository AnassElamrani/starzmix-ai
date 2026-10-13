from fastapi import FastAPI;
from app.users.router import usersRouter
from app.agent.router.test_tools import test_tools_router

app = FastAPI()

@app.get("/")
def __root():
    return {"response": "Hello"}

app.include_router(usersRouter)
app.include_router(test_tools_router)
