from pydantic import BaseModel

class GetMusicianDto(BaseModel):
    city: str
    genre: str
    instrument: str
    limit: int = 20