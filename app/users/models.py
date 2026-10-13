from uuid import UUID
from sqlmodel import SQLModel, Field
from datetime import datetime


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: UUID = Field(primary_key=True)
    email: str
    first_name: str | None = None
    last_name: str | None = None
    image_url: str | None = None
    profile_type: str | None = None
    user_type: str | None = None
    created_at: datetime
    ban_reason: str | None = None
    banned_at: datetime | None = None
