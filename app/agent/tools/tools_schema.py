# Tool definitions sent to OpenAI (function calling).
# With "strict": True, every parameter must be in "required"; optional ones accept null.

from app.core.config import MAX_RESULTS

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
                    "description": f"Maximum number of musicians to return (default {min(10, MAX_RESULTS)}, max {MAX_RESULTS}), or null",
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
                    "description": f"How many musicians to return (default {min(5, MAX_RESULTS)}, max {MAX_RESULTS}), or null",
                },
            },
            "required": ["instrument", "genre", "limit"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "search_posts",
        "description": "Search posts on starzmix (announcements users publish, e.g. 'looking for a drummer'), newest first. All filters are combined with AND; pass null for a filter the user did not mention. Many posts have no genre or instrument set, so prefer keyword when the user describes what the post is about.",
        "parameters": {
            "type": "object",
            "properties": {
                "type": {
                    "type": ["string", "null"],
                    "enum": ["OFFER", "REQUEST", None],
                    "description": "Post type, or null for both",
                },
                "city": {
                    "type": ["string", "null"],
                    "description": "Exact city name from list_cities (the author's city), or null",
                },
                "genre": {
                    "type": ["string", "null"],
                    "description": "Exact genre name from list_genres, or null",
                },
                "instrument": {
                    "type": ["string", "null"],
                    "description": "Exact instrument name from list_instruments, or null",
                },
                "keyword": {
                    "type": ["string", "null"],
                    "description": "One word to find in the title or text, in the language the posts are likely written in (e.g. 'drummer', 'gig'), or null",
                },
                "limit": {
                    "type": ["integer", "null"],
                    "description": f"Maximum number of posts to return (default {min(10, MAX_RESULTS)}, max {MAX_RESULTS}), or null",
                },
            },
            "required": ["type", "city", "genre", "instrument", "keyword", "limit"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]
