"""Built-in command handling for Jarvis.

Ported from the original desktop app, but adapted for the web:
- Launching local desktop apps (Calculator, Notepad, VS Code, Word, etc.)
  is removed — a web server cannot open programs on the visitor's machine.
- "Open <site>" commands instead return a link the user can click, since a
  server-side webbrowser.open() would open a browser on the SERVER, not on
  the visitor's device.

Returns:
    None if no built-in command matched (caller should fall back to AI).
    (response_text, link_or_None) tuple if a built-in command matched.
"""

from utils import google_search_url, current_time_string


def handle_command(prompt: str):
    lower = prompt.lower().strip()

    if not lower:
        return "I did not hear anything, Sir.", None

    if "assistant" in lower and any(w in lower for w in ["reply", "respond", "answer"]):
        return "I am listening, Sir. I will reply to your command when you speak it clearly.", None

    if "reply to this command" in lower or "reply this command" in lower or "reply to this" in lower:
        return "I heard your command, Sir. I am ready to respond when you give me the next instruction.", None

    if "youtube" in lower and ("open" in lower or lower == "youtube"):
        return "Opening YouTube, Sir.", "https://www.youtube.com"

    if "google" in lower and ("open" in lower or lower == "google") and "search" not in lower:
        return "Opening Google, Sir.", "https://www.google.com"

    if "stackoverflow" in lower or "stack overflow" in lower:
        return "Opening Stack Overflow, Sir.", "https://stackoverflow.com"

    if "portfolio" in lower:
        return "Opening your portfolio, Sir.", "https://nidhishthangam.github.io/Portfolio"

    if "bitbytech" in lower or "bit bytech" in lower:
        return "Opening Bitbytech, Sir.", "https://www.bitbytech.com"

    if any(p in lower for p in ["open website", "open site", "open browser", "open the website", "website", "site"]):
        return "Opening the website, Sir.", "https://www.bitbytetech.org"

    if "search for" in lower or (lower.startswith("search") and lower != "search"):
        if "search for" in lower:
            query = prompt.lower().split("search for", 1)[1].strip()
        else:
            query = prompt.lower().split("search", 1)[1].strip()
        query = query.replace("for ", "").strip()
        if query:
            return f"Searching Google for {query}, Sir.", google_search_url(query)

    if (
        "what time" in lower
        or "current time" in lower
        or lower.startswith("time")
        or ("time" in lower and ("what" in lower or "the" in lower))
    ):
        return f"Sir, the current time is {current_time_string()}", None

    if "how many languages" in lower and "india" in lower:
        return "India has 22 official languages recognized by the Constitution.", None

    if "how many official languages" in lower and "un" in lower:
        return "The United Nations has 6 official languages.", None

    if "how many languages" in lower:
        return "There are many languages in the world, but the exact number depends on how they are counted.", None

    if lower.startswith("hello") or lower.startswith("hi") or lower == "hi":
        return "Hello! I am Jarvis. How can I help you today?", None

    if "exit" in lower or "quit" in lower or "close" in lower:
        return "Goodbye Sir.", None

    return None
