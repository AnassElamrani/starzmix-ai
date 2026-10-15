from uuid import UUID
from sqlmodel import SQLModel, Field, Relationship
from app.cities.models import City
from app.genres.models import Genre
from app.instruments.models import Instrument


class MusicianProfileGenre(SQLModel, table=True):
    __tablename__ = "musician_profile_genre"

    musician_profile_id: UUID = Field(foreign_key="musician_profile.id", primary_key=True)
    genre_id: UUID = Field(foreign_key="genre.id", primary_key=True)


class MusicianProfileInstrument(SQLModel, table=True):
    __tablename__ = "musician_profile_instrument"

    musician_profile_id: UUID = Field(foreign_key="musician_profile.id", primary_key=True)
    instrument_id: UUID = Field(foreign_key="instrument.id", primary_key=True)


class MusicianProfile(SQLModel, table=True):
    __tablename__ = "musician_profile"

    id: UUID = Field(primary_key=True)
    first_name: str | None = None
    last_name: str | None = None
    bio: str | None = None
    location: str | None = None
    user_image: str | None = None
    sound_cloud_url: str | None = None
    spotify_url: str | None = None
    youtube_url: str | None = None
    city_id: UUID | None = Field(default=None, foreign_key="city.id")
    user_id: UUID | None = Field(default=None, foreign_key="users.id")

    city: City | None = Relationship()                                                # ≈ @ManyToOne
    genres: list[Genre] = Relationship(link_model=MusicianProfileGenre)                # ≈ @ManyToMany + @JoinTable
    instruments: list[Instrument] = Relationship(link_model=MusicianProfileInstrument)
