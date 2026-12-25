# Nice Try

A party game. Bhonpu, a petty truck horn, has caught you, and you get three replies to talk your way out. Pass the phone; the best excuse wins.

It listens to your excuse, argues back, and its voice changes with its mood. At the end you are **forgiven** or **cooked**.

Built for the Sarvam Year-End Hackathon, Beta Testers track.

## Sarvam in the game
| Product | What it does |
|---|---|
| Bulbul | performs every line in the character's mood |
| Sarvam 105B | plays the character |
| Sarvam Prism | decides whether you're forgiven |
| Dictate | lets you speak your excuse |
| Saaras | checks a line you flag as wrong |
| Mayura | translates the opening line |

## The test lab
This repo began as a stress lab for the voice, and that code is still here: round-trip checks, a mutating
auto-attacker (`auto.py`), a stress battery (`stress.py`), Document AI input and a Token Factory rival attacker.
The game reuses it: every "That sounded wrong" tap is logged as a lead to verify.

## Run it
You need Python 3.10+ and a Sarvam API key.

    pip install -r requirements.txt
    cp .env.example .env        # add your key; never commit .env
    python app.py

Game: http://localhost:8000/game &nbsp; Lab: http://localhost:8000

## Limits
Prism's verdict is for fun. Transcription can be wrong, so a flagged line is a lead and not a finding.
