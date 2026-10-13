from uuid import UUID
from sqlmodel import SQLModel, Field

class Instrument(SQLModel, table=True):
    __tablename__ = "instrument"

    id: UUID = Field(primary_key=True)
    name: str
    
