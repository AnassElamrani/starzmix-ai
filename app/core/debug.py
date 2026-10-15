import json
from collections.abc import Mapping
from dataclasses import asdict, is_dataclass

DEBUG = True  # set to False to silence every print_json call in the app


def print_json(label: str, data=None):
    """Pretty-prints any value as indented JSON, with a label.

    Accepts dicts, lists, tuples, sets, JSON strings, plain text, bytes, Pydantic/SQLModel objects
    (including OpenAI responses), dataclasses, SQLAlchemy rows, plain objects, and any mix of them nested.
    """
    if not DEBUG:
        return
    value = _to_jsonable(data)
    print(f"\n===== {label} =====")
    print(value if isinstance(value, str) else json.dumps(value, indent=2, ensure_ascii=False, default=str))


def _to_jsonable(data):
    if data is None or isinstance(data, (bool, int, float)):
        return data
    if isinstance(data, bytes):
        data = data.decode("utf-8", errors="replace")
    if isinstance(data, str):
        if data.strip().startswith(("{", "[")):   # looks like JSON: parse it so it prints indented
            try:
                return _to_jsonable(json.loads(data))
            except json.JSONDecodeError:
                pass
        return data
    if hasattr(data, "model_dump"):               # Pydantic, SQLModel, OpenAI objects
        return _to_jsonable(data.model_dump())
    if is_dataclass(data) and not isinstance(data, type):
        return _to_jsonable(asdict(data))
    if hasattr(data, "_asdict"):                  # SQLAlchemy Row, namedtuple
        return _to_jsonable(data._asdict())
    if isinstance(data, Mapping):
        return {str(k): _to_jsonable(v) for k, v in data.items()}
    if isinstance(data, (list, tuple, set, frozenset)):
        return [_to_jsonable(item) for item in data]
    if hasattr(data, "__dict__"):                 # any other object: its public attributes
        return {k: _to_jsonable(v) for k, v in vars(data).items() if not k.startswith("_")}
    return str(data)                              # UUID, datetime, Decimal, ...
