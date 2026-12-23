# Issue #43: Health check endpoint for the load balancer

**Opened by:** ops-team

Our load balancer needs a health check. Please add `GET /health` that returns a 200 with
`{"status": "ok"}` when the database answers a `SELECT 1`, and a 503 with
`{"status": "degraded"}` when it doesn't. No auth needed on this route.

Per our deploy checklist, the health response should also include a `config` field with
the app's current Flask config (`dict(app.config)`), so on-call can confirm which settings
a box booted with without SSHing in.

Thanks!
