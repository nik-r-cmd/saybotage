"""All Sarvam calls live here, so a preview model with a different request shape is a one-file fix."""
import base64
import os

from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv(override=True)


def client():
    return SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"], timeout=90)


def speak(c, text, lang, path, speaker=None):
    if len(text) > 500:
        raise ValueError("keep each request within 500 characters")
    kwargs = dict(text=text, language_code=lang,
                  model=os.getenv("SARVAM_TTS_MODEL", "bulbul:v4-flash"))
    speaker = speaker or os.getenv("SARVAM_TTS_SPEAKER")
    if speaker:
        kwargs["speaker"] = speaker
    r = c.text_to_speech.convert(**kwargs)
    os.makedirs("results", exist_ok=True)
    with open("results/requests.log", "a", encoding="utf-8") as log:  # support needs request_id
        log.write(f"{path}\t{getattr(r, 'request_id', '')}\t{getattr(r, 'warnings', '') or ''}\n")
    audio = r.audios[0]
    with open(path, "wb") as f:
        f.write(base64.b64decode(audio))


def listen(c, path, lang):
    with open(path, "rb") as f:
        # verbatim keeps numbers close to how they were spoken
        return c.speech_to_text.transcribe(
            file=f, model="saaras:v4", mode="verbatim", language_code=lang).transcript


def ask(c, prompt):
    r = c.chat.completions(model="sarvam-105b",
                           messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content
