import os

from dotenv import load_dotenv

load_dotenv()

ENV = os.environ.get("ENV", "local")

# Most musicians or posts one answer (and one tool call) can return, so a user can't list the whole app.
# Optional in .env: defaults to 10 if missing.
MAX_RESULTS = int(os.environ.get("MAX_RESULTS", "10"))
if MAX_RESULTS < 1:
    raise ValueError("MAX_RESULTS must be at least 1")

# app/core/config.py
OPENAI_TIMEOUT_SECONDS = float(os.environ.get("OPENAI_TIMEOUT_SECONDS", "30"))
OPENAI_MAX_RETRIES = int(os.environ.get("OPENAI_MAX_RETRIES", "1"))

# The model the prompt and evals are tuned for. Before changing it (here or on Render), run
# `uv run pytest evals/` with the new value. OpenAI offers no dated snapshot of gpt-6-luna (checked 2026-10-26);
# if one appears (gpt-6-luna-YYYY-MM-DD), pin that instead.
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-6-luna")
