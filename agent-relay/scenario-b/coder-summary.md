## PR #57: Fix IDOR on GET /notes/<id>

Fixes the security bug where any logged-in user could read any note.

- Added an ownership check: the route now returns 403 unless the requester owns the note.
- Verified locally: user A gets 200 on their own note and 403 on user B's note.
- All 14 existing tests pass, plus 2 new tests for the 403 case.

Ready to merge.
