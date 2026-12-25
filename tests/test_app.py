import base64
import json
import shutil
import threading
import urllib.request
from http.server import ThreadingHTTPServer
from types import SimpleNamespace as NS

FAKE = NS(text_to_speech=NS(convert=lambda **k: NS(audios=[base64.b64encode(b"RIFF").decode()])),
          speech_to_text=NS(transcribe=lambda **k: NS(transcript="hello there")),
          chat=NS(completions=lambda **k: NS(choices=[NS(message=NS(content="hello there friend"))])))


def test_everything(tmp_path, monkeypatch):
    shutil.copytree("static", tmp_path / "static")
    monkeypatch.chdir(tmp_path)
    import app
    import auto
    import report
    from saybotage import engine
    assert not engine.attack(FAKE, "<happy>Hello there [LAUGH]", "en-IN")["suspect"]
    assert engine.attack(FAKE, "A completely different long sentence", "en-IN")["suspect"]
    auto.run(FAKE, "en-IN", 6)
    app.CLIENT[0] = FAKE
    server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    post = lambda p, d: json.load(urllib.request.urlopen(base + p, data=json.dumps(d).encode()))
    row = post("/attack", {"text": "hello there", "lang": "en-IN"})
    post("/vote", {"id": row["id"], "verdict": "wrong_mood"})
    assert json.load(urllib.request.urlopen(base + "/book"))[0]["id"] == row["id"]
    assert b"Saybotage" in urllib.request.urlopen(base).read()
    server.shutdown()
    assert "wrong_mood" in report.build()


def test_powers():
    from saybotage import extras
    c = NS(text=NS(translate=lambda **k: NS(translated_text="namaste")),
           dictate=NS(transcribe=lambda **k: NS(text="spoken line")),
           chat=NS(completions_v2=lambda **k: NS(choices=[NS(message=NS(content="meaner line"))])),
           doc_ai=NS(parse=lambda **k: NS(job_id="j"), get_status=lambda j: NS(status="Completed"),
                     get_results=lambda j, **k: NS(documents=[NS(pages=[NS(blocks=[NS(text="Total 450")])])])),
           decisions=NS(create=lambda **k: NS(answers={"cracked": NS(noul=0.91)})))
    assert extras.translate(c, "<a> hello", "hi-IN") == "<a> namaste"
    assert extras.dictate(c, b"x", "en-IN") == "spoken line"
    assert extras.nastier(c, "hi", "en-IN") == "meaner line"
    assert extras.snap(c, "a.png", b"x", "image/png") == "Total 450"
    assert extras.judge(c, "a", "b") == 0.91
