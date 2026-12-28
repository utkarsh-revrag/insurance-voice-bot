"""Settings: read from .env locally, and from Vercel's environment when live."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

DATABASE_URL = os.environ["DATABASE_URL"]
LIVEKIT_URL = os.environ["LIVEKIT_URL"]
LIVEKIT_API_KEY = os.environ["LIVEKIT_API_KEY"]
LIVEKIT_API_SECRET = os.environ["LIVEKIT_API_SECRET"]

# Vercel sets VERCEL=1 on its own servers
IS_LIVE = os.getenv("VERCEL") == "1"

MAX_CALL_SECONDS = int(os.getenv("MAX_CALL_SECONDS", "120"))
CALLS_PER_PERSON = int(os.getenv("CALLS_PER_PERSON", "3"))
# Higher than CALLS_PER_PERSON because everyone in one office shares an internet address
CALLS_PER_NETWORK = int(os.getenv("CALLS_PER_NETWORK", "15"))
CALLS_PER_HOUR = int(os.getenv("CALLS_PER_HOUR", "15"))
CALLS_IN_TOTAL = int(os.getenv("CALLS_IN_TOTAL", "15"))
