import time
from uuid import UUID

from langsmith import traceable
from app.core.tracing import clean_inputs

# Short conversation memory, one conversation per user, kept in this process only (lost on restart).
# Only question/answer text is stored, never tool results, to keep tokens and memory low.
MAX_TURNS = 5             # 1 turn = 1 user question + 1 assistant answer
TTL_SECONDS = 30 * 60     # forget a conversation after 30 minutes without a new message

# user_id -> {"messages": [{"role": ..., "content": ...}, ...], "updated_at": float}
_history: dict[UUID, dict] = {}


@traceable(process_inputs=clean_inputs)
def get_history(user_id: UUID) -> list[dict]:
    """The user's recent messages, oldest first, or [] if they have none or it expired."""
    entry = _history.get(user_id)
    if entry is None:
        return []
    if time.monotonic() - entry["updated_at"] > TTL_SECONDS:
        _history.pop(user_id, None)  # pop with a default: no error if another request removed it first
        return []
    return list(entry["messages"])  # a copy, so the caller can't change the stored list


@traceable(process_inputs=clean_inputs)
def save_turn(user_id: UUID, prompt: str, answer: str) -> None:
    """Adds one question and its answer, keeping only the last MAX_TURNS turns."""
    messages = get_history(user_id)  # [] if expired: an old conversation is not continued
    messages.append({"role": "user", "content": prompt})
    messages.append({"role": "assistant", "content": answer})
    _history[user_id] = {"messages": messages[-MAX_TURNS * 2:], "updated_at": time.monotonic()}
