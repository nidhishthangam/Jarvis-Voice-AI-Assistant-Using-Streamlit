"""Small helper utilities used across the Jarvis Streamlit app."""

import urllib.parse
from datetime import datetime


def google_search_url(query: str) -> str:
    """Build a Google search URL for a given query string."""
    return f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}"


def current_time_string() -> str:
    """Return the current time formatted like '03:45 PM'."""
    return datetime.now().strftime("%I:%M %p")
