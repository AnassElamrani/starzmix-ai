import hashlib
from uuid import UUID

from sqlmodel import Session

# What LangSmith records as a traced function's inputs (@traceable(process_inputs=...)).
# Never send the DB session, the asker's profile object or a raw user id to the tracing service.


def hash_user_id(user_id: UUID | None) -> str | None:
    """Short stable hash: groups traces by user without exposing the real users.id."""
    return hashlib.sha256(str(user_id).encode()).hexdigest()[:12] if user_id else None


def clean_inputs(inputs: dict) -> dict:
    """Drops sessions and the asker profile, hashes user_id, keeps everything else."""
    cleaned = {}
    for key, value in inputs.items():
        if isinstance(value, Session) or key == "asker":
            continue
        cleaned[key] = hash_user_id(value) if key == "user_id" else value
    return cleaned


def ask_inputs(inputs: dict) -> dict:
    """ask(): the question first, under "input", so the dashboard's Input column previews it."""
    return {"input": inputs.get("prompt"), "user": hash_user_id(inputs.get("user_id")), "model": inputs.get("model")}
