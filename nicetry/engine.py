"""One attack = generate speech, transcribe it back, compare. The machine only suspects; people confirm."""
import json
import os
import re
import uuid

from nicetry import api
from nicetry.score import cer, normalize

TAG = re.compile(r"<[^<>]*>|\[[^\[\]]*\]")
LANGS = ["en-IN", "hi-IN", "te-IN", "ta-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "mr-IN", "pa-IN", "od-IN"]
THRESHOLD = 0.15


def config():
    try:
        return json.load(open("private/config.json", encoding="utf-8"))
    except FileNotFoundError:
        return {"tags": [], "voices": {}}


def log(name, row):
    os.makedirs("results", exist_ok=True)
    with open(f"results/{name}.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def rows(name):
    path = f"results/{name}.jsonl"
    if not os.path.exists(path):
        return []
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def spoken_form(c, plain, lang):
    """How a person would read the line aloud, so digits do not count as errors."""
    if not re.search(r"[0-9₹$%]|\b[A-Z]{2,}\b|\.\S", plain):
        return plain
    try:
        out = api.ask(c, f"Rewrite this {lang} sentence exactly as a native speaker would say it aloud, with numbers, "
                         f"symbols and abbreviations written out as words. Reply with the sentence only.\n{plain}")
        return (out or "").strip().splitlines()[-1].replace("|", " ") or plain
    except Exception:
        return plain


def attack(c, text, lang, source="player"):
    text = text.strip()
    plain = " ".join(TAG.sub(" ", text).split())
    if lang not in LANGS or not plain or len(text) > 500:
        raise ValueError("need some words, a supported language and at most 500 characters")
    os.makedirs("audio", exist_ok=True)
    aid = uuid.uuid4().hex[:12]
    path = f"audio/{aid}.wav"
    api.speak(c, text, lang, path, config()["voices"].get(lang))
    heard = api.listen(c, path, lang)
    spoken = spoken_form(c, plain, lang)
    score = round(cer(heard, plain.replace("|", " ") + "|" + spoken), 3)
    # words from inside a tag showing up in the audio
    tag_words = {w for t in TAG.findall(text) for w in normalize(t).split()}
    leaked = sorted(tag_words & set(normalize(heard).split()) - set(normalize(plain).split()))
    row = {"id": aid, "text": text, "lang": lang, "source": source, "heard": heard, "expected": spoken,
           "cer": score, "leaked": leaked, "suspect": score > THRESHOLD or bool(leaked)}
    try:
        from nicetry import extras
        row["prism"] = extras.judge(c, spoken, heard)
    except Exception as e:  # the judge is a bonus; never lose an attack over it
        print("judge skipped:", str(e)[-200:])
        row["prism"] = None
    log("attacks", row)
    return row
