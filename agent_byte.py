"""Agent Byte - Step 1: Setup (client, case file loader, safe generate())."""

import json
import os
import random
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()  # .env file se GEMINI_API_KEY aur GEMINI_MODEL load karta hai

MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
CASE_FILE = "case_file.json"
RETRY_CODES = {429, 500, 503}  # rate limit, server error, overloaded

_client = None  # lazy: pehli dafa zaroorat par banega


def get_client() -> genai.Client:
    """Create the Gemini client once and reuse it."""
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY missing. .env file me key daalo.")
        _client = genai.Client(api_key=api_key)
    return _client


def load_case(path: str = CASE_FILE) -> dict:
    """Read the case file from disk and return it as a dict."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def generate(contents, config=None, model: str = MODEL,
             max_retries: int = 5, base_delay: float = 1.0):
    """Call Gemini safely: retry with exponential backoff on 429/500/503."""
    for attempt in range(1, max_retries + 1):
        try:
            return get_client().models.generate_content(
                model=model, contents=contents, config=config
            )
        except errors.APIError as e:
            if e.code not in RETRY_CODES or attempt == max_retries:
                raise  # ya to hamari galti (400/401/404) ya retries khatam
            wait = base_delay * (2 ** (attempt - 1)) + random.uniform(0, 1)
            print(f"[retry {attempt}/{max_retries}] error {e.code}, {wait:.1f}s wait...")
            time.sleep(wait)