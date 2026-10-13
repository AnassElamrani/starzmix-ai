from uuid import UUID
from sqlmodel import SQLModel, Field


class City(SQLModel, table=True):
    __tablename__ = "city"

    id: UUID = Field(primary_key=True)
    name: str
    latitude: float
    longitude: float

