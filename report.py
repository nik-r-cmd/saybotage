import os
from collections import Counter

from saybotage import engine


def build():
    attacks = {a["id"]: a for a in engine.rows("attacks")}
    votes = {v["id"]: v["verdict"] for v in engine.rows("votes") if v["id"] in attacks}
    suspects = [a for a in attacks.values() if a["suspect"]]
    out = ["# Crack Book", "", f"Attacks: {len(attacks)}. Machine suspects: {len(suspects)}. Human-checked: {len(votes)}.", "",
           "## Human verdicts", ""]
    out += [f"- {k}: {n}" for k, n in Counter(votes.values()).most_common()]
    out += ["", "## Confirmed by a listener", ""]
    for i, v in votes.items():
        a = attacks[i]
        if v != "survived":
            out += [f"### {v} ({a['lang']})", f"- Input: `{a['text']}`", f"- Heard by transcription: {a['heard']}",
                    f"- Clip: audio/{i}.wav", ""]
    out += ["## Unchecked suspects (not findings yet)", ""]
    out += [f"- audio/{a['id']}.wav: {a['text']}" for a in suspects if a["id"] not in votes]
    return "\n".join(out)


if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)
    open("results/CRACKBOOK.md", "w", encoding="utf-8").write(build())
    print(build())
