"""Run the stress battery. Skips lines already done, so you never pay twice.
  python stress.py --dry              # count lines, spend nothing
  python stress.py --max 5
  python stress.py --only numbers
Then open results/listen.html and judge by ear."""
import argparse
import html
import json
import os

from saybotage import api, engine


def battery():
    out = []
    for p in ("data/battery.json", "private/battery_tags.json"):
        if os.path.exists(p):
            out += json.load(open(p, encoding="utf-8"))
    return out


def page():
    body = ["<!doctype html><meta charset=utf-8><title>Stress results</title><table border=1 cellpadding=6>",
            "<tr><th>category<th>typed<th>machine heard<th>flag<th>audio"]
    for r in sorted(engine.rows("stress"), key=lambda r: r["category"]):
        cells = [html.escape(str(x)) for x in (r["category"], r["text"], r["heard"], "CHECK" if r["suspect"] else "")]
        body.append("<tr><td>" + "<td>".join(cells) + f"<td><audio controls preload=none src='../audio/{r['id']}.wav'></audio>")
    os.makedirs("results", exist_ok=True)
    open("results/listen.html", "w", encoding="utf-8").write("".join(body))


def run(c, items, limit):
    done = {(r["text"], r["lang"]) for r in engine.rows("stress")}
    todo = [i for i in items if (i["text"].strip(), i["lang"]) not in done][:limit]
    for n, item in enumerate(todo, 1):
        try:
            row = engine.attack(c, item["text"], item["lang"], source="stress")
            engine.log("stress", dict(row, category=item["category"]))
            print(n, len(todo), item["category"], "CHECK" if row["suspect"] else "ok")
        except Exception as e:
            print(n, len(todo), item["category"], "ERROR", str(e)[-250:])
            if "403" in str(e) or "422" in str(e) or "credit" in str(e).lower():
                break
        page()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--max", type=int, default=5)
    p.add_argument("--only")
    p.add_argument("--dry", action="store_true")
    a = p.parse_args()
    items = [i for i in battery() if not a.only or i["category"].startswith(a.only)]
    if a.dry:
        print(len(items), "lines,", sum(len(i["text"]) for i in items), "characters")
    else:
        run(api.client(), items, a.max)
