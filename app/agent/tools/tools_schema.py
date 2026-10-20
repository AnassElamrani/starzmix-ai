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
                    "description": "Maximum number of musicians to return (default 10, max 50), or null",
                },
            },
            "required": ["city", "genre", "instrument", "limit"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "find_nearest_musicians",
        "description": "Find the musicians closest to the user asking, ranked by distance in km (same city first, then the nearest cities). Use it for 'closest', 'nearest', 'near me', 'around me'. The user's location is known automatically; never ask for it unless this tool returns an error. Distance is city-level: everyone in one city is at the same distance.",
        "parameters": {
            "type": "object",
            "properties": {
                "instrument": {
                    "type": ["string", "null"],
                    "description": "Exact instrument name from list_instruments, or null",
                },
                "genre": {
                    "type": ["string", "null"],
                    "description": "Exact genre name from list_genres, or null",
                },
                "limit": {
                    "type": ["integer", "null"],
                    "description": "How many musicians to return (default 5, max 50), or null",
                },
            },
            "required": ["instrument", "genre", "limit"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]
