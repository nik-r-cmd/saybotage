import base64
import json
import os
import re
import time
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from saybotage import api, engine, extras, game

VERDICTS = {"survived", "wrong_words", "wrong_mood", "read_tag", "weird_audio"}
AUDIO = re.compile(r"^/audio/([0-9a-f]{12})\.wav$")
LIMIT = int(os.getenv("ATTACKS_PER_10_MIN", "8"))
TOTAL = int(os.getenv("ATTACKS_TOTAL", "300"))  # protects your credits
hits, used, CLIENT = defaultdict(list), [0], [None]


class Handler(BaseHTTPRequestHandler):
    def send(self, body, kind="application/json", code=200):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Access-Control-Allow-Origin", "*")  # lets the Lovable frontend call this
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        m = AUDIO.match(self.path)
        if self.path == "/":
            return self.send(open("static/index.html", "rb").read(), "text/html; charset=utf-8")
        if self.path == "/game":
            return self.send(open("static/game.html", "rb").read(), "text/html; charset=utf-8")
        if self.path == "/game/scenes":
            return self.send(game.scenes())
        if self.path == "/config":
            return self.send({"tags": engine.config()["tags"], "langs": engine.LANGS})
        if self.path == "/book":
            attacks = {a["id"]: a for a in engine.rows("attacks")}
            book = [dict(attacks[v["id"]], verdict=v["verdict"]) for v in engine.rows("votes")
                    if v["id"] in attacks and v["verdict"] != "survived"]
            return self.send(book[::-1][:30])
        if m and os.path.exists(f"audio/{m[1]}.wav"):
            return self.send(open(f"audio/{m[1]}.wav", "rb").read(), "audio/wav")
        self.send({"error": "not found"}, code=404)

    def do_POST(self):
        try:
            data = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 8_000_000)))
            if self.path == "/vote":
                if data["verdict"] not in VERDICTS or data["id"] not in {a["id"] for a in engine.rows("attacks")}:
                    raise ValueError("bad vote")
                engine.log("votes", {"id": data["id"], "verdict": data["verdict"]})
                return self.send({"ok": True})
            if self.path not in ("/attack", "/translate", "/nastier", "/dictate", "/snap",
                                 "/game/start", "/game/reply", "/game/flag"):
                return self.send({"error": "not found"}, code=404)
            who = self.headers.get("CF-Connecting-IP") or self.client_address[0]
            hits[who] = [t for t in hits[who] if time.time() - t < 600]
            if len(hits[who]) >= LIMIT or used[0] >= TOTAL:
                return self.send({"error": "Attack limit reached. Try later."}, code=429)
            hits[who].append(time.time())
            used[0] += 1
            CLIENT[0] = CLIENT[0] or api.client()
            c, lang = CLIENT[0], data["lang"]
            if lang not in engine.LANGS:
                raise ValueError("unsupported language")
            if self.path == "/game/start":
                return self.send(game.start(c, data["scene"], lang))
            if self.path == "/game/reply":
                return self.send(game.reply(c, data["session"], data["text"]))
            if self.path == "/game/flag":
                return self.send(game.flag(c, data["audio"], data.get("problem", "")))
            if self.path == "/attack":
                return self.send(engine.attack(c, data["text"], lang))
            if self.path == "/translate":
                text = extras.translate(c, data["text"][:500], lang)
            elif self.path == "/nastier":
                text = extras.nastier(c, data["text"][:500], lang)
            elif self.path == "/dictate":
                text = extras.dictate(c, base64.b64decode(data["file"]), lang)
            else:
                text = extras.snap(c, data["name"][-60:], base64.b64decode(data["file"]), data["type"])
            self.send({"text": text})
        except ValueError as e:
            self.send({"error": str(e)[:200]}, code=400)
        except Exception as e:
            print("error:", e)  # details stay in your terminal, not the player's browser
            self.send({"error": "The voice could not be generated. Check the terminal."}, code=502)


if __name__ == "__main__":
    print("Open http://localhost:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
