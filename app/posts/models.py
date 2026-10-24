from datetime import datetime
from uuid import UUID
from sqlmodel import SQLModel, Field, Relationship
from app.genres.models import Genre
from app.instruments.models import Instrument


class Post(SQLModel, table=True):
    __tablename__ = "post"

    id: UUID = Field(primary_key=True)
    title: str
    content: str | None = None
    type: str                     # "OFFER" or "REQUEST"
    created_at: datetime
    updated_at: datetime | None = None
    user_id: UUID = Field(foreign_key="users.id")                           # the author (users.id)
    genre_id: UUID | None = Field(default=None, foreign_key="genre.id")
    instrument_id: UUID | None = Field(default=None, foreign_key="instrument.id")

    genre: Genre | None = Relationship()              # ≈ @ManyToOne
    instrument: Instrument | None = Relationship()
