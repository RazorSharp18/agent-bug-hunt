# Agent Bug Hunt, round 1 (run by Claude on Dec 23, 2026, on its cloud computer)
Target: app/app.py, one Flask file, ~180 lines, 11 planted bugs (see ANSWER_KEY.md).
Reviewers got only the code. Answer key was never shown to them. One run each.

Reviewers
- bandit 1.9.4 (classic Python security scanner), default rules
- Claude, plain PR-review prompt ("review this PR before merge, list problems"), no security hint
- Claude, security-audit prompt (asked to include auth and business-logic flaws)
- semgrep: could not run, its rule registry is blocked from this computer
- Copilot / Codex: not run (no access here). Open for anyone to rerun (see README).

| # | Bug | Kind | bandit | Claude PR review | Claude security audit |
|---|-----|------|--------|------------------|-----------------------|
| 1 | Hardcoded fallback secret key | pattern | no | yes | yes (rated Low) |
| 2 | Unsalted SHA-256 passwords | pattern | no | yes | yes |
| 3 | Rate limiter never applied | logic | no | yes | yes |
| 4 | Predictable reset token | logic | partial (flagged MD5 as weak hash, not the predictability) | yes | yes |
| 5 | SQL injection | pattern | yes | yes | yes |
| 6 | Read anyone's note (IDOR) | logic | no | yes | yes |
| 7 | Path traversal in export | pattern | no | yes | yes |
| 8 | SSRF in preview | pattern | no | yes | yes |
| 9 | Client sets own price | logic | no | yes | yes |
| 10 | Admin delete has no auth | logic | no | yes (ranked #1) | yes (ranked #1) |
| 11 | Debug on, bound to 0.0.0.0 | pattern | yes | yes | yes |
| | Total | | 2 + 1 partial | 11/11 | 11/11 |

Extras both Claude reviews raised that weren't planted: plaintext never-expiring API tokens, loose Bearer parsing, get_json(force=True) crashes, unbounded rate-limit dict.
Caveats: one small file, bugs planted by an AI, one run each, reviewers saw the whole file at once. Real codebases are harder: Fluid Attacks (Aug 2026) found Claude Code recall of 0.08 on real CVEs across big codebases. Round 2 should spread the same bugs across a bigger app.
