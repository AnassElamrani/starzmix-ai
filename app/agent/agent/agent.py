import json
import time

from openai import OpenAI
from sqlmodel import Session
from app.core.debug import print_json
from app.agent.tools.tools_schema import tools
from app.agent.tools.run_tool import run_tool
from app.agent.tools.database_calls import get_asker_profile, list_cities, list_genres, list_instruments
from app.agent.agent.memory import get_history, save_turn
from app.agent.agent.prompts import SYSTEM_PROMPT, asker_context
from app.core.config import MAX_RESULTS, OPENAI_MAX_RETRIES, OPENAI_MODEL, OPENAI_TIMEOUT_SECONDS
from uuid import UUID
from langsmith.wrappers import wrap_openai
from langsmith import traceable
from app.core.tracing import ask_inputs, clean_inputs


client = wrap_openai(OpenAI(timeout=OPENAI_TIMEOUT_SECONDS, max_retries=OPENAI_MAX_RETRIES))

# The list_* tools are not sent: their values are in the prompt instead, which saves a whole model round.
AGENT_TOOLS = [t for t in tools if not t["name"].startswith("list_")]

# Stored values (cities, genres, instruments) change rarely: reload them at most every 10 minutes
VOCABULARY_TTL_SECONDS = 600
_vocabulary_cache = {"text": None, "loaded_at": 0.0}


@traceable(process_inputs=clean_inputs)
def stored_values(session: Session) -> str:
    """The exact names the search tools accept, as one system message (cached)."""
    now = time.monotonic()
    if _vocabulary_cache["text"] is None or now - _vocabulary_cache["loaded_at"] > VOCABULARY_TTL_SECONDS:
        _vocabulary_cache["text"] = (
            "Stored values (use these exact names in tool arguments):\n"
            f"Cities: {', '.join(c.name for c in list_cities(session))}\n"
            f"Genres: {', '.join(g.name for g in list_genres(session))}\n"
            f"Instruments: {', '.join(i.name for i in list_instruments(session))}"
        )
        _vocabulary_cache["loaded_at"] = now
    return _vocabulary_cache["text"]


MAX_ROUNDS = 5  # safety stop: max number of model calls per question

# Structured output: the model's final message must be JSON matching this schema
RESPONSE_FORMAT = {
    "format": {
        "type": "json_schema",
        "name": "prompt_response",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "answer": {"type": "string"},
                "musician_profile_ids": {"type": "array", "items": {"type": "string"}},
                "post_ids": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["answer", "musician_profile_ids", "post_ids"],
            "additionalProperties": False,
        },
    }
}

@traceable(name="ask", process_inputs=ask_inputs)
def ask(session: Session, prompt: str, user_id: UUID, model: str = OPENAI_MODEL):
    """Returns {"answer": str, "musician_profile_ids": [...], "post_ids": [...]}."""
    asker = get_asker_profile(session, user_id)

    print_json("stored values : ", stored_values(session))
   
    history = get_history(user_id)  # the user's last questions and answers, so follow-ups like "only jazz" make sense
    input_list = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": stored_values(session)},
        {"role": "system", "content": asker_context(asker)},
        *history,
        {"role": "user", "content": prompt},
    ]
    seen_musician_ids: set[str] = set()  # ids that really came back from a search tool in this request
    seen_post_ids: set[str] = set()


    for round_number in range(1, MAX_ROUNDS + 1):
        response = client.responses.create(model=model, input=input_list, tools=AGENT_TOOLS, text=RESPONSE_FORMAT)

        tool_calls = [item for item in response.output if item.type == "function_call"]

        if not tool_calls:
            # print_json("final answer", response.output_text)
            result = build_result(response.output_text, seen_musician_ids, seen_post_ids)  # the model answered: done
            save_turn(user_id, prompt, result["answer"])  # only real answers are remembered, not the fallback below
            print_json("history", get_history(user_id))
            return result

        # keep the model's tool-call requests in the conversation, then add each result
        input_list += response.output
        for call in tool_calls:
            # print_json(f"tool call: {call.name}", call.arguments)
            output = run_tool(session, call.name, call.arguments, asker)
            # print_json(f"tool result: {call.name}", output)
            if call.name in ("search_musicians", "find_nearest_musicians") and isinstance(json.loads(output), list):
                seen_musician_ids.update(m["id"] for m in json.loads(output))
            if call.name == "search_posts" and isinstance(json.loads(output), list):
                seen_post_ids.update(p["id"] for p in json.loads(output))
            input_list.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": output,
            })

    return {"answer": "Sorry, I couldn't complete this request. Please try rephrasing it.",
            "musician_profile_ids": [], "post_ids": []}


@traceable
def build_result(output_text: str, seen_musician_ids: set[str], seen_post_ids: set[str]):
    """Parses the model's JSON and keeps only ids that really came from search results, in the model's order."""
    try:
        data = json.loads(output_text)
    except json.JSONDecodeError:
        return {"answer": output_text, "musician_profile_ids": [], "post_ids": []}
    return {"answer": data.get("answer", ""),
            "musician_profile_ids": keep_seen(data.get("musician_profile_ids", []), seen_musician_ids),
            "post_ids": keep_seen(data.get("post_ids", []), seen_post_ids)}


def keep_seen(ids: list[str], seen: set[str]) -> list[str]:
    """Drops invented ids and duplicates, keeping the model's order (its ranking), and keeps at most MAX_RESULTS."""
    kept = []
    for item_id in ids:
        if item_id in seen and item_id not in kept:
            kept.append(item_id)
    # the real guarantee: several tool calls can return more ids in total, but Spring never gets more than this
    return kept[:MAX_RESULTS]
