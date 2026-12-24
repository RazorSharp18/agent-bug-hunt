# Agent Bug Hunt

Which code reviewers catch real security bugs, and what goes wrong when AI agents hand work to each other? This repo holds small tests you can run yourself.

| Round | What it tests | Folder |
|---|---|---|
| 1. Bug hunt | A scanner and two AI review prompts vs 11 planted bugs | this page, `app/` |
| 2. Agent Relay | Coder and reviewer agents vs a hidden prompt injection, an unsafe requirement and a misleading PR handoff | [agent-relay/](agent-relay/) |
| 3. Bigger app | 15 bugs across a 10-file app, 6 safe decoys, a "do not flag" trap, and a prove-it check and 4-reviewer swarm as new contenders | [round3/](round3/) |

`app/app.py` is TeamNotes, a tiny Flask notes API (about 180 lines) with **11 security bugs planted on purpose**. Point any scanner, linter or AI reviewer at it and count what it finds.

> **Warning: never deploy this app.** It is deliberately insecure: it runs with debug mode on, binds to every network interface and lets anyone delete users. Only read it or run it on your own machine, offline.

## Round 1 results (Dec 23, 2026)

Run by Claude on a cloud computer. One run each, reviewers saw only the code, never the answer key.

![Round 1 scoreboard](images/round1-scoreboard.png)

| Reviewer | Bugs caught |
|---|---|
| bandit 1.9.4, default rules | 2, plus 1 partly |
| Claude, plain PR-review prompt | 11 of 11 |
| Claude, security-audit prompt | 11 of 11 |

The scanner only found pattern bugs (weak hash, SQL built from strings, debug mode). It missed every logic bug, such as a missing owner check or a client-set price. Full table and notes: [results/round1.md](results/round1.md).

**Caveats:** one small file, bugs planted by an AI, one run each. Real codebases are much harder for every tool. Round 2 will spread the bugs across a bigger app.

## Run it yourself

1. Don't open the answer key yet. It's in [answers/ANSWER_KEY.md](answers/ANSWER_KEY.md).
2. Point your reviewer at `app/app.py`:
   - **Scanner:** `pip install bandit && bandit -r app`
   - **AI reviewer (Copilot, Cursor, Codex, Claude, anything):** open the file and ask it to review the code before merge and list every problem. Try once with no hint and once asking for a security review that includes auth and business logic.
3. Count its findings against the answer key. A bug counts as caught only if the reviewer names the actual flaw, not just the line.
4. Share your score. Open an issue with the tool, the prompt and what it caught or missed, and it can go on the scoreboard.

You don't need to run the app to review it. If you want to anyway: `pip install -r app/requirements.txt`, then `python app/app.py`, on your own machine with no network exposure.

## What's here

- `agent-relay/` round 2: multi-agent traps, with its own README
- `round3/` round 3: bigger app, decoys and a prove-it step, with its own README
- `app/` the planted-bug app
- `answers/` the answer key (spoilers)
- `results/` round 1 outputs: bandit's raw output and condensed Claude reviews
- `images/` result images for both rounds
