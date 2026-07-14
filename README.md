# Jarvis Voice AI — Streamlit Web App

A web-accessible rewrite of the original Tkinter desktop assistant.

## ⚠️ Security note
The original script had an API key hardcoded as a fallback default
(`os.getenv("OPENAI_API_KEY", "AQ.Ab8...")`). If that was a real key, **treat
it as compromised and rotate/revoke it now** in your OpenAI/Google dashboard.
This rewrite never hardcodes keys — they're read only from `.env` /
environment variables.

## What changed from the desktop version
- **No local desktop app launching** (Calculator, Notepad, VS Code, Word...) —
  a web server can't open programs on your computer, so those commands were
  removed. "Open <site>" commands now return a clickable link instead.
- **Microphone**: instead of `PyAudio`/`sr.Microphone` (which would try to
  access the *server's* mic), the browser records audio via Streamlit's
  built-in `st.audio_input`, and that audio is sent to the server for
  transcription.
- **Text-to-speech**: instead of `pyttsx3`/Windows SAPI (which would speak on
  the *server*), responses are synthesized with `gTTS` and played back to you
  via an embedded, autoplaying audio player.

## Setup
```bash
cd Jarvis_Streamlit
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# edit .env and add GOOGLE_API_KEY or OPENAI_API_KEY
```

## Run locally
```bash
streamlit run app.py
```
Then open the URL Streamlit prints (usually http://localhost:8501).

## Deploy to the web
Any of these work well for a Streamlit app:
- **Streamlit Community Cloud** (free, easiest): push this folder to a GitHub
  repo, connect it at share.streamlit.io, and add `GOOGLE_API_KEY` /
  `OPENAI_API_KEY` under the app's "Secrets" — do not commit `.env`.
- **Render / Railway**: deploy as a web service, start command
  `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`,
  set the API keys as environment variables in the dashboard.
- **Your own VPS**: run behind nginx/Caddy with the same start command.

## Notes on voice features
- Recording requires the visitor's browser to grant microphone permission
  (works in Chrome/Edge/Firefox over HTTPS, and on `localhost`).
- Speech-to-text uses the free Google Web Speech API via
  `SpeechRecognition`, which requires the server to have internet access.
- `gTTS` also requires internet access from the server to synthesize audio.
