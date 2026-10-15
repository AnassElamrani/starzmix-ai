# Tool definitions sent to OpenAI (function calling).
# With "strict": True, every parameter must be in "required"; optional ones accept null.

tools = [
    {
        "type": "function",
        "name": "list_cities",
        "description": "List all city names stored in starzmix. Call it to get the exact city name before searching musicians (e.g. 'casa' -> 'casablanca').",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "list_genres",
        "description": "List all music genre names stored in starzmix. Call it to get the exact genre name before searching musicians (e.g. 'hip hop' -> 'Hip-Hop').",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "list_instruments",
        "description": "List all instrument names stored in starzmix. Call it to get the exact instrument name before searching musicians (e.g. 'guitare' -> 'Guitar').",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "search_musicians",
        "description": "Search musicians on starzmix. All filters are combined with AND; pass null for a filter the user did not mention. Use exact names from list_cities, list_genres and list_instruments.",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": ["string", "null"],
                    "description": "Exact city name from list_cities, or null",
                },
                "genre": {
                    "type": ["string", "null"],
                    "description": "Exact genre name from list_genres, or null",
                },
                "instrument": {
                    "type": ["string", "null"],
                    "description": "Exact instrument name from list_instruments, or null",
                },
                "limit": {
                    "type": ["integer", "null"],
                    "description": "Maximum number of musicians to return (default 20, max 50), or null",
                },
            },
            "required": ["city", "genre", "instrument", "limit"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]
