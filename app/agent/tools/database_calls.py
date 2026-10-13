from sqlmodel import Session, select
from app.cities.models import City
from app.instruments.models import Instrument
from app.genres.models import Genre

def list_cities(session : Session):
    cities = session.exec(select(City)).all()
    return cities

def list_instruments(session: Session):
    instruments = session.exec(select(Instrument)).all()
    return instruments

def list_genres(session: Session):
    genres = session.exec(select(Genre)).all()
    return genres