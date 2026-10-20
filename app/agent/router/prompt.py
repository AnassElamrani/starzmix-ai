import openai
from fastapi import APIRouter, Depends, HTTPException
from app.agent.agent.agent import ask
from app.agent.router.promptRequestDto import PromptRequestDto
from app.agent.router.promptResponseDto import PromptResponseDto
from app.core.database import SessionDep
from app.core.security import verify_api_key

# every route on this router requires the X-API-Key header (checked before the route runs)
agentRouter = APIRouter(tags=["agent"], dependencies=[Depends(verify_api_key)])  # no prefix: Spring calls POST /prompt


@agentRouter.post('/prompt', response_model=PromptResponseDto)
def prompt(body : PromptRequestDto, session: SessionDep):
    print('--->', body)
    try:
        result = ask(session, body.prompt, body.user_id)
    except openai.APIError:
        # OpenAI is down, rate-limited or rejected our key: tell Spring the upstream failed, without details
        raise HTTPException(status_code=502, detail="AI provider unavailable")
    return PromptResponseDto(**result)
