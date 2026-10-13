from uuid import UUID
from sqlmodel import SQLModel, Field

class Genre(SQLModel, table=True):
    __tablename__ = "genre"

    id: UUID = Field(primary_key=True)
    name: str
    
