from uuid import UUID

from sqlmodel import Session, select
from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload, selectinload
from app.cities.models import City
from app.instruments.models import Instrument
from app.genres.models import Genre
from app.musicians.models import MusicianProfile
from app.posts.models import Post
from app.core.config import MAX_RESULTS
from app.core.tracing import clean_inputs
from langsmith import traceable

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
    exclude_profile_id: UUID | None = None,
):
    # selectinload ≈ JOIN FETCH: loads city, genres and instruments of all results in 1 extra query each
    query = select(MusicianProfile).options(
        joinedload(MusicianProfile.city),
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
    if exclude_profile_id:
        query = query.where(MusicianProfile.id != exclude_profile_id)  # never return the asker to themselves
    musicians = session.exec(query.limit(min(limit, MAX_RESULTS))).all()  # never more than MAX_RESULTS rows
    return [to_musician_summary(m) for m in musicians]


def to_musician_summary(musician: MusicianProfile):
    # only what the model needs to choose and answer; Spring renders the card (photo, links) from the id
    return {
        "id": musician.id,
        "name": f"{musician.first_name or ''} {musician.last_name or ''}".strip(),
        "city": musician.city.name if musician.city else None,
        "location": musician.location,
        "genres": [g.name for g in musician.genres],
        "instruments": [i.name for i in musician.instruments],
        "bio": musician.bio,
    }

@traceable(process_inputs=clean_inputs, process_outputs=lambda output: {"profile_found": output is not None})
def get_asker_profile(session: Session, user_id: UUID):
    """The asking user's own musician profile (or None if they have none), with city, genres and instruments."""
    query = select(MusicianProfile).where(MusicianProfile.user_id == user_id).options(
        joinedload(MusicianProfile.city),
        selectinload(MusicianProfile.genres),
        selectinload(MusicianProfile.instruments),
    )
    return session.exec(query).first()


def find_nearest_musicians(
    session: Session,
    origin_latitude: float,
    origin_longitude: float,
    instrument: str | None = None,
    genre: str | None = None,
    limit: int = 10,
    exclude_profile_id: UUID | None = None,
):
    """Musicians ranked by distance between their city and the origin (city-level: same city = 0 km)."""
    # haversine formula: great-circle distance in km between two latitude/longitude points
    distance_km = 6371 * 2 * func.asin(func.sqrt(
        func.power(func.sin(func.radians(City.latitude - origin_latitude) / 2), 2)
        + func.cos(func.radians(origin_latitude)) * func.cos(func.radians(City.latitude))
        * func.power(func.sin(func.radians(City.longitude - origin_longitude) / 2), 2)
    ))
    query = (
        select(MusicianProfile, distance_km.label("distance_km"))
        .join(City, MusicianProfile.city_id == City.id)
        .options(
            joinedload(MusicianProfile.city),
            selectinload(MusicianProfile.genres),
            selectinload(MusicianProfile.instruments),
        )
    )
    if genre:
        query = query.where(MusicianProfile.genres.any(Genre.name.ilike(genre)))
    if instrument:
        query = query.where(MusicianProfile.instruments.any(Instrument.name.ilike(instrument)))
    if exclude_profile_id:
        query = query.where(MusicianProfile.id != exclude_profile_id)
    query = query.order_by(distance_km, MusicianProfile.id).limit(min(limit, MAX_RESULTS))  # id: stable order inside a city
    return [
        {**to_musician_summary(musician), "distance_km": round(distance)}
        for musician, distance in session.exec(query).all()
    ]


def search_posts(
    session: Session,
    post_type: str | None = None,
    city: str | None = None,
    genre: str | None = None,
    instrument: str | None = None,
    keyword: str | None = None,
    limit: int = 10,
    exclude_user_id: UUID | None = None,
):
    """Posts (offers and requests), newest first. The city is the author's city: post has no city column."""
    # outer joins ≈ LEFT JOIN: a post whose author has no musician profile or no city is still found (city = None)
    query = (
        select(Post, City.name)
        .outerjoin(MusicianProfile, MusicianProfile.user_id == Post.user_id)
        .outerjoin(City, MusicianProfile.city_id == City.id)
        .options(joinedload(Post.genre), joinedload(Post.instrument))
    )
    if post_type:
        query = query.where(Post.type == post_type.upper())
    if city:
        query = query.where(City.name.ilike(city))
    if genre:
        query = query.where(Post.genre.has(Genre.name.ilike(genre)))
    if instrument:
        query = query.where(Post.instrument.has(Instrument.name.ilike(instrument)))
    if keyword:
        # autoescape: a % or _ typed by the user is matched literally, not as a wildcard
        query = query.where(or_(Post.title.icontains(keyword, autoescape=True),
                                Post.content.icontains(keyword, autoescape=True)))
    if exclude_user_id:
        query = query.where(Post.user_id != exclude_user_id)  # never return the asker's own posts
    query = query.order_by(Post.created_at.desc(), Post.id).limit(min(limit, MAX_RESULTS))
    return [to_post_summary(post, city_name) for post, city_name in session.exec(query).all()]


def to_post_summary(post: Post, city_name: str | None):
    # only what the model needs to choose and answer; Spring renders the post card from the id
    return {
        "id": post.id,
        "type": post.type,
        "title": post.title,
        "content": post.content,  # at most 255 characters in the database
        "genre": post.genre.name if post.genre else None,
        "instrument": post.instrument.name if post.instrument else None,
        "city": city_name,
        "created_at": post.created_at.date().isoformat(),
    }
