import os

from dotenv import load_dotenv

load_dotenv()

# Most musicians or posts one answer (and one tool call) can return, so a user can't list the whole app.
# Optional in .env: defaults to 10 if missing.
MAX_RESULTS = int(os.environ.get("MAX_RESULTS", "10"))
if MAX_RESULTS < 1:
    raise ValueError("MAX_RESULTS must be at least 1")
