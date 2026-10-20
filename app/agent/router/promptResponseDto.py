from uuid import UUID
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


# Contract with the Spring app (its StarzMixResponse record): the JSON field names must match exactly.
# Python uses snake_case; to_camel makes the JSON say "musicianProfileIds" and "postIds".
class PromptResponseDto(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    answer: str
    musician_profile_ids: list[UUID] = []  # musician_profile.id, ranked best first
    post_ids: list[UUID] = []
