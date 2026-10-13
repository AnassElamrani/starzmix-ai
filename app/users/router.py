from fastapi import APIRouter
from app.core.database import SessionDep
from app.users import service

usersRouter = APIRouter(prefix="/users")

@usersRouter.get("/all", tags=["Users"])
def get_all_users( session: SessionDep):
    users = service.find_all_users(session)
    print("users : ", users)
    return { "result": users }
