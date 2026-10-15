from fastapi import APIRouter
from app.agent.agent.agent import ask
from app.agent.router.promptDto import PromptDto
from app.core.database import SessionDep

agentRouter = APIRouter(prefix="/agent", tags=["agent"])


@agentRouter.post('/prompt')
def prompt(body : PromptDto, session: SessionDep):
    answer = ask(session, body.prompt)
    return answer