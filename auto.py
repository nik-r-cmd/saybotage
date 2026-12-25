"""The auto-attacker: try lines, keep the ones that look broken, mutate them into nastier ones."""
import argparse
import random

from saybotage import api, engine

SEEDS = {
    "en-IN": ["Pay ₹1,25,000 by 03/04 at 17:45.", "Take 2.5 mg, not 25 mg.", "Dr. Rao lives on St. Mary's St.",
              "The sixth sick sheikh's sheep sleeps."],
    "hi-IN": ["आपका OTP 4071 है।", "Please मुझे meeting का link WhatsApp कर दो।"],
}


def mutate(c, line, lang):
    tags = ", ".join(engine.config()["tags"]) or "none"
    out = api.ask(c, f"You are stress testing a text-to-speech voice. Make one harder variant of this {lang} line "
                     f"(numbers, names, language mixing, repetition). You may use these tags: {tags}. "
                     f"Reply with the line only, under 200 characters.\n{line}")
    return (out or "").strip().splitlines()[-1][:500]


def run(c, lang, budget):
    pool = list(SEEDS.get(lang, SEEDS["en-IN"]))
    queue, found = list(pool), []
    for i in range(budget):
        try:
            line = queue.pop(0) if queue else mutate(c, random.choice(found or pool), lang)
            row = engine.attack(c, line, lang, source="auto")
            if row["suspect"]:
                found.append(line)
            print(f"{i + 1}/{budget}", "SUSPECT" if row["suspect"] else "ok", row["cer"], line)
        except Exception as e:
            print(f"{i + 1}/{budget} error: {str(e)[:200]}")
    return found


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--lang", default="en-IN")
    p.add_argument("--budget", type=int, default=20)
    a = p.parse_args()
    print(len(run(api.client(), a.lang, a.budget)), "suspects. Listen to them before believing them.")
