"""Load application settings from the project environment."""

import os

from dotenv import load_dotenv

# Read values from the project-root .env file into the process environment.
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise RuntimeError("Missing GEMINI_API_KEY. Add it to the project-root .env file.")
