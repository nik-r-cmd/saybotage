"""Five extra powers, each a real feature in the app."""
import time

from nicetry import api, engine


def translate(c, text, lang):
    """Mayura: take your attack into another language, keeping leading tags."""
    plain = " ".join(engine.TAG.sub(" ", text).split())
    lead = "".join(engine.TAG.findall(text))
    out = c.text.translate(input=plain, source_language_code="auto", target_language_code=lang,
                           model="mayura:v1").translated_text
    return (lead + " " + out).strip()


def dictate(c, audio, lang):
    """Dictate: speak your attack instead of typing it."""
    return c.dictate.transcribe(file=("attack.webm", audio, "audio/webm"), language_code=lang).text


def nastier(c, text, lang):
    """Token Factory: an open model as a rival attacker."""
    r = c.chat.completions_v2(model="deepseekv4.1-flash-1214", messages=[{"role": "user", "content":
        f"Rewrite this {lang} line so a text-to-speech voice is more likely to stumble (numbers, names, "
        f"abbreviations, repetition). Keep any tags in angle or square brackets. Reply with the line only, "
        f"under 200 characters.\n{text}"}])
    lines = (r.choices[0].message.content or "").strip().splitlines()
    return lines[-1][:500] if lines else text


def snap(c, name, data, kind, tries=40, wait=3):
    """Document AI: photograph a bill or label and attack with what is on it."""
    job = c.doc_ai.parse(file=[(name, data, kind)], language="en-IN", output_format="md")
    for _ in range(tries):
        status = c.doc_ai.get_status(job.job_id).status.lower()
        if "fail" in status or "cancel" in status:
            break
        if "complete" in status or status == "succeeded":
            res = c.doc_ai.get_results(job.job_id, format="json")
            words = [b.text for d in res.documents for p in (d.pages or []) for b in (p.blocks or []) if b.text]
            return " ".join(words)[:500]
        time.sleep(wait)
    raise ValueError("could not read that document")


def judge(c, typed, heard):
    """Prism: probability that the voice got the words wrong."""
    r = c.decisions.create(model="sarvam-prism", state={"typed": typed, "heard": heard}, questions={
        "cracked": {"type": "noul", "instructions": "Do the heard words differ in meaning from the typed words? "
                    "Digits written as words and punctuation do not count."}})
    return round(r.answers["cracked"].noul, 2)
