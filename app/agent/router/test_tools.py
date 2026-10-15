from fastapi import APIRouter
from app.agent.tools.database_calls import list_cities, list_genres, list_instruments, search_musicians
from app.core.database import SessionDep
from app.agent.router.getMusicianDto import GetMusicianDto


test_tools_router = APIRouter(prefix="/agent", tags=["agent"])

@test_tools_router.get('/cities')
def get_all_cities(session: SessionDep):
    return list_cities(session)

@test_tools_router.get('/instruments')
def get_all_cities(session: SessionDep):
    return list_instruments(session)


@test_tools_router.get('/genres')
def get_all_cities(session: SessionDep):
    return list_genres(session)

@test_tools_router.post('/searchMusician')
def list_musician(session: SessionDep, body: GetMusicianDto):
    return search_musicians(session, body.city, body.genre, body.instrument)