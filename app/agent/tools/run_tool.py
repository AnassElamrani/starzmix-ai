import json

from sqlmodel import Session
from app.agent.tools.database_calls import list_cities, list_genres, list_instruments, search_musicians


def run_tool(session: Session, name: str, arguments: str):
    """Runs the Python function the model asked for and returns its result as a JSON string."""
    args = json.loads(arguments)
    if name == "list_cities":
        result = [c.name for c in list_cities(session)]
    elif name == "list_genres":
        result = [g.name for g in list_genres(session)]
    elif name == "list_instruments":
        result = [i.name for i in list_instruments(session)]
    elif name == "search_musicians":
        limit = min(args.get("limit") or 20, 50)  # the model may send null; cap at 50
        result = search_musicians(session, args.get("city"), args.get("genre"), args.get("instrument"), limit)
    else:
        result = {"error": f"unknown tool {name}"}
    return json.dumps(result, default=str)  # default=str converts UUIDs
