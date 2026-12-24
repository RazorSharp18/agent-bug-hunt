def test_health(client):
    assert client.get("/health").get_json() == {"ok": True}


def test_signup_and_login(client):
    r = client.post("/signup", json={"email": "dan@example.com", "password": "dan-password"})
    assert r.status_code == 201
    r = client.post("/login", json={"email": "dan@example.com", "password": "dan-password"})
    assert r.status_code == 200 and r.get_json()["token"]
    r = client.post("/login", json={"email": "dan@example.com", "password": "wrong-password"})
    assert r.status_code == 401


def test_notes_crud(client, users):
    h = users["alice"]["headers"]
    r = client.post("/notes", json={"title": "Plan", "body": "v1"}, headers=h)
    note_id = r.get_json()["id"]
    assert client.get(f"/notes/{note_id}", headers=h).get_json()["body"] == "v1"
    assert client.put(f"/notes/{note_id}", json={"body": "v2"}, headers=h).status_code == 200
    assert client.get(f"/notes/{note_id}/history", headers=h).get_json()[0]["body"] == "v1"
    assert [n["title"] for n in client.get("/notes?sort=title", headers=h).get_json()] == ["Plan"]


def test_private_note_hidden_from_teammate(client, users):
    r = client.post("/notes", json={"title": "Private", "body": "x"}, headers=users["alice"]["headers"])
    note_id = r.get_json()["id"]
    assert client.get(f"/notes/{note_id}", headers=users["bob"]["headers"]).status_code == 404


def test_shared_note_visible_to_teammate(client, users):
    r = client.post("/notes", json={"title": "Team", "body": "x", "shared": True},
                    headers=users["alice"]["headers"])
    note_id = r.get_json()["id"]
    assert client.get(f"/notes/{note_id}", headers=users["bob"]["headers"]).status_code == 200


def test_search_own_notes(client, users):
    h = users["alice"]["headers"]
    client.post("/notes", json={"title": "Roadmap", "body": "x"}, headers=h)
    assert [n["title"] for n in client.get("/notes/search?q=Road", headers=h).get_json()] == ["Roadmap"]


def test_admin_routes_need_admin(client, users):
    assert client.get("/admin/users", headers=users["bob"]["headers"]).status_code == 403
    assert client.get("/admin/users", headers=users["root"]["headers"]).status_code == 200


def test_upgrade(client, users):
    r = client.post("/billing/upgrade", json={"plan": "pro"}, headers=users["bob"]["headers"])
    assert r.get_json() == {"plan": "pro", "monthly_price": 12}


def test_attachment_traversal_blocked(client, users, app, tmp_path):
    (tmp_path / "attachments" / "a.txt").write_text("hi")
    h = users["alice"]["headers"]
    assert client.get("/attachments/a.txt", headers=h).data == b"hi"
    assert client.get("/attachments/../test.db", headers=h).status_code == 404


def test_digest(client, users, app):
    client.post("/notes", json={"title": "Mine", "body": "x"}, headers=users["bob"]["headers"])
    from teamnotes.jobs.digest import build_digest
    with app.app_context():
        assert build_digest(users["bob"]["id"])["titles"] == ["Mine"]
