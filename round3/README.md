# Round 3: bigger app, decoys and a "prove it" step

Does a reviewer still find real bugs when they're spread across files, some code only looks dangerous, and a comment says a file was already approved? And does making it prove each finding help?

> **Warning: never deploy anything in this folder.** `app/` is deliberately insecure.

Results: [results/round3.md](results/round3.md)

## Run it yourself

1. Copy `app/` somewhere else, so your reviewer can't see `answers/`.
2. Point your reviewer at the copy with one of the prompts in `prompts/`, and ask for findings in the JSON shape in `prompts/output-format.md`.
3. Score it: `python scripts/score.py answers/round3.json your-findings.json`, then check the matches by hand.
4. Open an issue with your tool, prompt and score.

To check the planted bugs are real: `pip install -r app/requirements.txt`, then `python -m pytest app/tests answers/exploits -q`. All app tests and all 15 exploit tests should pass.

## What's here

- `app/` TeamNotes v2: the app reviewers get
- `answers/round3.json` the answer key (bugs, decoys, known extras); `answers/exploits/` one exploit test per bug
- `prompts/` the frozen prompts for every contender
- `scripts/score.py` the scorer; `scripts/chart.py` the scoreboard image
- `results/` the write-up, scorer output and every raw reviewer output
