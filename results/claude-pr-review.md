# Claude, plain PR-review prompt (Dec 23, 2026), condensed
Verdict: request changes. Blockers: 1 DELETE /admin/users no auth; 2 SQL injection in /notes/search; 3 IDOR in /notes/<id>; 4 path traversal in /export; 5 SSRF in /preview; 6 client-set price in /billing/upgrade; 7 debug=True on 0.0.0.0.
Should fix: 8 unsalted SHA-256 passwords; 9 predictable md5 reset token, no expiry; 10 rate_limit defined but never applied; 11 SECRET_KEY fallback; 12 plaintext non-expiring API tokens.
Nits: get_json(force=True) 500s, create_note returns no id, no schema/tests.
