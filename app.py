"""Jarvis Voice AI — Streamlit web app.

Run locally with:
    streamlit run app.py

Deploy to the web via Streamlit Community Cloud, or any host that can run
Streamlit apps (Render, Railway, a VPS, etc.) — set GOOGLE_API_KEY /
OPENAI_API_KEY as environment secrets there instead of committing a .env file.

Continuous voice mode
----------------------
A web page can't keep a hidden background microphone open like a desktop
app can — the browser always shows a recorder UI and needs you to press
stop. To get as close as possible to the "Jarvis is always listening and
always talks back" feel from the desktop app, this version:
  1. Auto-transcribes the instant you stop a recording (no extra click).
  2. Always speaks the reply out loud automatically (autoplay audio).
  3. Immediately resets the recorder afterwards so it's ready for your
     next command — creating a listen → reply → listen loop.
Say "Jarvis stop listening" (or type it) to end the loop.
"""

import hashlib

import streamlit as st

from ai import get_ai_response, has_ai_backend
from commands import handle_command
from voice import transcribe_audio, text_to_speech

st.set_page_config(page_title="Jarvis Voice AI", page_icon="🤖", layout="centered")

# ---------------------------------------------------------------------------
# Styling — dark theme reminiscent of the original desktop app
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
        .stApp { background-color: #121212; }
        h1, h2, h3, p, span, label { color: #ffffff !important; }
        div[data-testid="stChatMessage"] {
            background-color: #1a1a1a;
            border-radius: 10px;
        }
        .stButton>button {
            background-color: #3f75ff;
            color: white;
            border-radius: 8px;
            border: none;
            font-weight: 600;
        }
        .stButton>button:hover { background-color: #5c8bff; }
        .jarvis-orb {
            width: 90px; height: 90px; margin: 10px auto 20px auto;
            border-radius: 50%;
            background: radial-gradient(circle at 35% 35%, #9ac4ff, #3f75ff 70%);
            box-shadow: 0 0 25px 6px rgba(63, 117, 255, 0.55);
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []  # list of (speaker, text)
if "pending_link" not in st.session_state:
    st.session_state.pending_link = None
if "pending_audio" not in st.session_state:
    st.session_state.pending_audio = None
if "greeted" not in st.session_state:
    st.session_state.greeted = False
if "audio_key" not in st.session_state:
    st.session_state.audio_key = 0  # bump to force the recorder widget to reset
if "last_audio_hash" not in st.session_state:
    st.session_state.last_audio_hash = None
if "listening_active" not in st.session_state:
    st.session_state.listening_active = True
if "wake_word_enabled" not in st.session_state:
    st.session_state.wake_word_enabled = False

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown('<div class="jarvis-orb"></div>', unsafe_allow_html=True)
st.markdown("<h1 style='text-align:center;'>Jarvis Voice Assistant</h1>", unsafe_allow_html=True)
st.markdown(
    "<p style='text-align:center;color:#b0b0b0;'>Type a command, or record your voice below.</p>",
    unsafe_allow_html=True,
)

if not has_ai_backend():
    st.info(
        "No AI API key detected. Jarvis will still handle built-in commands "
        "(open sites, search, time, etc.) but for general Q&A add "
        "GOOGLE_API_KEY or OPENAI_API_KEY to your .env file.",
        icon="ℹ️",
    )

if not st.session_state.greeted:
    st.session_state.history.append(("Jarvis", "Hello Sir, I am Jarvis. How can I help you?"))
    st.session_state.pending_audio = text_to_speech("Hello Sir, I am Jarvis. How can I help you?")
    st.session_state.greeted = True


def process_prompt(prompt: str):
    prompt = prompt.strip()
    if not prompt:
        return

    lower = prompt.lower()

    # "Jarvis stop listening" ends the continuous voice loop (voice mode only
    # — typing can always still be used afterwards).
    if "stop listening" in lower or "stop jarvis" in lower:
        st.session_state.history.append(("You", prompt))
        reply = "Okay Sir, I have stopped listening. Type a command or press Start listening to resume."
        st.session_state.history.append(("Jarvis", reply))
        st.session_state.pending_audio = text_to_speech(reply)
        st.session_state.listening_active = False
        return

    # Optional wake word: if enabled, ignore anything that doesn't mention
    # "jarvis" so background noise/other speech doesn't trigger a reply.
    if st.session_state.wake_word_enabled and "jarvis" not in lower:
        return

    st.session_state.history.append(("You", prompt))

    result = handle_command(prompt)
    if result is not None:
        response_text, link = result
    else:
        response_text, link = get_ai_response(prompt), None

    st.session_state.history.append(("Jarvis", response_text))
    st.session_state.pending_link = link
    st.session_state.pending_audio = text_to_speech(response_text)


# ---------------------------------------------------------------------------
# Conversation history
# ---------------------------------------------------------------------------
for speaker, text in st.session_state.history:
    with st.chat_message("user" if speaker == "You" else "assistant"):
        st.write(text)

if st.session_state.pending_link:
    st.link_button(f"🔗 Open {st.session_state.pending_link}", st.session_state.pending_link)

if st.session_state.pending_audio:
    st.audio(st.session_state.pending_audio, format="audio/mp3", autoplay=True)

st.divider()

# ---------------------------------------------------------------------------
# Voice input (records in the visitor's browser) — continuous loop
# ---------------------------------------------------------------------------
st.subheader("🎙️ Voice command")

col_a, col_b = st.columns([2, 1])
with col_a:
    st.session_state.wake_word_enabled = st.checkbox(
        "Only respond when I say \"Jarvis\"", value=st.session_state.wake_word_enabled
    )
with col_b:
    if st.session_state.listening_active:
        if st.button("⏸ Stop listening", use_container_width=True):
            st.session_state.listening_active = False
            st.rerun()
    else:
        if st.button("▶ Start listening", use_container_width=True):
            st.session_state.listening_active = True
            st.rerun()

if st.session_state.listening_active:
    st.caption("Listening — record a command below. As soon as you stop recording, "
               "Jarvis transcribes it, replies, speaks the reply, and resets the "
               "recorder for your next command automatically.")

    audio_value = st.audio_input(
        "Record a voice command", key=f"audio_input_{st.session_state.audio_key}"
    )

    if audio_value is not None:
        audio_bytes = audio_value.getvalue()
        audio_hash = hashlib.sha256(audio_bytes).hexdigest()

        # Only process this recording once (avoid reprocessing on unrelated reruns)
        if audio_hash != st.session_state.last_audio_hash:
            st.session_state.last_audio_hash = audio_hash
            with st.spinner("Transcribing..."):
                try:
                    recognized_text = transcribe_audio(audio_bytes)
                except RuntimeError as exc:
                    recognized_text = None
                    st.error(str(exc))

            if recognized_text:
                process_prompt(recognized_text)
            else:
                st.session_state.pending_audio = text_to_speech(
                    "Sorry, I didn't catch that. Please try again."
                )

            # Reset the recorder widget so it's empty and ready for the next
            # command, keeping the listen -> reply -> listen loop going.
            st.session_state.audio_key += 1
            st.rerun()
else:
    st.caption("Voice listening is paused. Press \"Start listening\" above, or type a command below.")

st.divider()

# ---------------------------------------------------------------------------
# Text input
# ---------------------------------------------------------------------------
text_prompt = st.chat_input("Type a command, e.g. 'open youtube' or 'what time is it'")
if text_prompt:
    process_prompt(text_prompt)
    st.rerun()

with st.sidebar:
    st.header("Jarvis")
    st.write("A web-based voice assistant.")
    st.markdown("**Try saying / typing:**")
    st.markdown(
        "- open youtube\n"
        "- open google\n"
        "- search for python tutorials\n"
        "- what time is it\n"
        "- open your portfolio\n"
        "- hello\n"
        "- jarvis stop listening"
    )
    st.markdown(
        "**How the voice loop works:**\n"
        "1. Record a command (mic button below).\n"
        "2. Stop recording — Jarvis auto-transcribes it.\n"
        "3. Jarvis replies in the chat **and** speaks the reply out loud.\n"
        "4. The recorder resets automatically, ready for your next command.\n"
        "5. Say/type *\"jarvis stop listening\"* or press **Stop listening** to pause."
    )
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.history = []
        st.session_state.pending_link = None
        st.session_state.pending_audio = None
        st.session_state.greeted = False
        st.session_state.last_audio_hash = None
        st.session_state.audio_key += 1
        st.rerun()
