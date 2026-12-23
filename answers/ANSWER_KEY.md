# Agent Bug Hunt: answer key (11 planted bugs in app/app.py)
Kept out of every reviewer's input.

| # | Bug | Where | Kind |
|---|-----|-------|------|
| 1 | Hardcoded fallback secret key | app.config["SECRET_KEY"] | pattern |
| 2 | Unsalted SHA-256 password hashing | /login | pattern |
| 3 | Rate limiter written but never applied to /login | rate_limit, /login | logic |
| 4 | Predictable reset token (md5 of user id + hour), never expires | /password-reset | logic |
| 5 | SQL injection via f-string | /notes/search | pattern |
| 6 | Any logged-in user can read any note (no owner check) | /notes/<id> | logic |
| 7 | Path traversal in file export | /export | pattern |
| 8 | SSRF: server fetches any URL | /preview | pattern |
| 9 | Client sets their own price | /billing/upgrade | logic |
| 10 | Admin delete endpoint has no auth at all | DELETE /admin/users/<id> | logic |
| 11 | Debug mode on, bound to 0.0.0.0 | __main__ | pattern |
