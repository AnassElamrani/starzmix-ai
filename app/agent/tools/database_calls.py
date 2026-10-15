from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from app.cities.models import City
from app.instruments.models import Instrument
from app.genres.models import Genre
from app.musicians.models import MusicianProfile

def list_cities(session : Session):
    cities = session.exec(select(City)).all()
    return cities

def list_instruments(session: Session):
    instruments = session.exec(select(Instrument)).all()
    return instruments

def list_genres(session: Session):
    genres = session.exec(select(Genre)).all()
    return genres


def search_musicians(
    session: Session,
    city: str | None = None,
    genre: str | None = None,
    instrument: str | None = None,
    limit: int = 20,
):
    # selectinload ≈ JOIN FETCH: loads city, genres and instruments of all results in 1 extra query each
    query = select(MusicianProfile).options(
        selectinload(MusicianProfile.city),
        selectinload(MusicianProfile.genres),
        selectinload(MusicianProfile.instruments),
    )
    # has() / any() use the relationships: SQLAlchemy writes the link-table part as an EXISTS subquery
    if city:
        query = query.where(MusicianProfile.city.has(City.name.ilike(city)))
    if genre:
        query = query.where(MusicianProfile.genres.any(Genre.name.ilike(genre)))
    if instrument:
        query = query.where(MusicianProfile.instruments.any(Instrument.name.ilike(instrument)))
    musicians = session.exec(query.limit(limit)).all()
    return [to_musician_summary(m) for m in musicians]


def to_musician_summary(musician: MusicianProfile):
    return {
        "id": musician.id,
        "name": f"{musician.first_name or ''} {musician.last_name or ''}".strip(),
        "city": musician.city.name if musician.city else None,
        "location": musician.location,
        "genres": [g.name for g in musician.genres],
        "instruments": [i.name for i in musician.instruments],
        "bio": musician.bio,
        "image_url": musician.user_image,
        "links": {
            "spotify": musician.spotify_url,
            "youtube": musician.youtube_url,
            "soundcloud": musician.sound_cloud_url,
        },
    }