"""Voice I/O for the web version of Jarvis.

Speech-to-text: the browser records audio (via st.audio_input in app.py) and
sends the bytes here to be transcribed with SpeechRecognition's Google Web
Speech API. No local microphone / PyAudio access is needed or possible on a
web server.

Text-to-speech: uses gTTS to synthesize an MP3 in memory, which is then
played back in the visitor's browser via st.audio(..., autoplay=True).
pyttsx3 / Windows SAPI are NOT usable here because they would speak out loud
on the SERVER, not for the person using the web app.
"""

import io

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    from gtts import gTTS
except ImportError:
    gTTS = None


def transcribe_audio(audio_bytes: bytes):
    """Transcribe recorded audio bytes (WAV) to text.

    Returns the recognized text, or None if nothing could be understood.
    Raises RuntimeError if the recognition service itself fails.
    """
    if sr is None:
        raise RuntimeError(
            "SpeechRecognition is not installed. Run: pip install SpeechRecognition"
        )
    if not audio_bytes:
        return None

    recognizer = sr.Recognizer()
    try:
        audio_file = io.BytesIO(audio_bytes)
        with sr.AudioFile(audio_file) as source:
            audio_data = recognizer.record(source)
        return recognizer.recognize_google(audio_data, language="en-US")
    except sr.UnknownValueError:
        return None
    except sr.RequestError as exc:
        raise RuntimeError(f"Speech recognition service error: {exc}")


def text_to_speech(text: str, lang: str = "en"):
    """Synthesize speech audio (MP3 bytes) for the given text.

    Returns None if text is empty or gTTS is unavailable / fails
    (e.g. no internet access from the server).
    """
    if not text or not text.strip():
        return None
    if gTTS is None:
        return None

    try:
        tts = gTTS(text=text, lang=lang)
        buffer = io.BytesIO()
        tts.write_to_fp(buffer)
        buffer.seek(0)
        return buffer.read()
    except Exception:
        return None
