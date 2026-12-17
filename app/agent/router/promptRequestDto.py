from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


# Contract with the Spring app (its StarzMixRequest record): JSON is {"prompt": "...", "userId": "<uuid>"}.
class PromptRequestDto(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    prompt: str = Field(min_length=10, max_length=500)  # as the user typed it; Spring already enforces not-blank and the length cap
    user_id: UUID                      # users.id of the asker (not musician_profile.id), set by Spring from the JWT
