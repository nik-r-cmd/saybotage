import base64
from types import SimpleNamespace as NS

said = []
FAKE = NS(text_to_speech=NS(convert=lambda **k: (said.append(k["text"]), NS(audios=[base64.b64encode(b"RIFF").decode()]))[1]),
          speech_to_text=NS(transcribe=lambda **k: NS(transcript="heard it")),
          text=NS(translate=lambda **k: NS(translated_text="translated opener")),
          decisions=NS(create=lambda **k: NS(answers={"forgiven": NS(noul=0.8)})),
          chat=NS(completions=lambda **k: NS(choices=[NS(message=NS(
              content='sure {"say": "Really?", "mood": "whisper", "anger": 70, "roast": "nice"}'))])))


def test_round(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from saybotage import game
    first = game.start(FAKE, "omw", "hi-IN")
    assert first["say"] == "translated opener"
    for turn in (1, 2, 3):
        r = game.reply(FAKE, first["session"], "bus was late")
        assert r["turn"] == turn and r["say"] == "Really?" and r["done"] == (turn == 3)
    assert r["verdict"] == "forgiven" and r["roast"] == "nice"
    assert game.flag(FAKE, r["audio"], "odd")["heard"] == "heard it"
    assert game.parse("no json")[0] == "no json"
    try:
        game.reply(FAKE, first["session"], "one more")
    except ValueError:
        pass
    else:
        raise AssertionError("fourth reply accepted")
