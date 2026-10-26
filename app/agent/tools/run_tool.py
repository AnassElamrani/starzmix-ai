import json
from langsmith import traceable
from app.core.tracing import clean_inputs

from sqlmodel import Session
from app.agent.tools.database_calls import (
    find_nearest_musicians, list_cities, list_genres, list_instruments, search_musicians, search_posts,
)
from app.musicians.models import MusicianProfile


@traceable(run_type="tool", process_inputs=clean_inputs)
def run_tool(session: Session, name: str, arguments: str, asker: MusicianProfile | None = None):
    """Runs the Python function the model asked for and returns its result as a JSON string.

    asker is the verified user's own profile, loaded by our code from the userId Spring sent. It is never
    taken from the model's arguments, so the model can't choose whose profile is excluded or whose location is used.
    """
    asker_profile_id = asker.id if asker else None
    try:
        args = json.loads(arguments)
        if name == "list_cities":
            result = [c.name for c in list_cities(session)]
        elif name == "list_genres":
            result = [g.name for g in list_genres(session)]
        elif name == "list_instruments":
            result = [i.name for i in list_instruments(session)]
        elif name == "search_musicians":
            limit = args.get("limit") or 10  # the model may send null; the query caps it at MAX_RESULTS
            result = search_musicians(session, args.get("city"), args.get("genre"), args.get("instrument"), limit,
                                      exclude_profile_id=asker_profile_id)
        elif name == "find_nearest_musicians":
            if asker is None or asker.city is None:
                result = {"error": "the user's location is unknown; ask them which city they mean, then use search_musicians"}
            else:
                limit = args.get("limit") or 5
                result = find_nearest_musicians(session, asker.city.latitude, asker.city.longitude,
                                                args.get("instrument"), args.get("genre"), limit,
                                                exclude_profile_id=asker_profile_id)
        elif name == "search_posts":
            limit = args.get("limit") or 10
            result = search_posts(session, args.get("type"), args.get("city"), args.get("genre"),
                                  args.get("instrument"), args.get("keyword"), limit,
                                  exclude_user_id=asker.user_id if asker else None)
        else:
            result = {"error": f"unknown tool {name}"}
    except Exception:
        # tell the model the tool failed, without leaking internal details; reset the session for the next tool
        session.rollback()
        result = {"error": f"{name} failed, try again with different arguments"}
    return json.dumps(result, default=str)  # default=str converts UUIDs
