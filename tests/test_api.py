"""API test: ยิง HTTP ผ่าน TestClient แล้วตรวจ status code และ JSON ที่ตอบกลับ"""


def create(client, url="https://example.com/hello"):
    return client.post("/api/links", json={"url": url})


# ตัวอย่างที่เขียนให้แล้ว (จะถูกข้ามจนกว่า fixture client ใน conftest.py จะเสร็จ)
def test_healthz_ok(client):
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "database": "ok"}


def test_healthz_503_when_database_is_broken(client, tmp_path):
    client.app.state.service.repo.path = str(tmp_path)

    assert client.get("/healthz").status_code == 503


# ตัวอย่างที่เขียนให้แล้ว: หน้าเว็บที่ / ต้องมีฟอร์มย่อลิงก์
def test_index_page_has_form(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "<form" in res.text


def test_create_link(client):
    res = client.post("/api/links", json={"url": "https://example.com"})

    assert res.status_code == 201
    body = res.json()
    assert len(body["code"]) == 6
    assert body["short_url"] == f"https://sho.rt/{body['code']}"


def test_create_rejects_bad_url_with_422(client):
    res = client.post("/api/links", json={"url": "javascript:alert(1)"})

    assert res.status_code == 422
    assert "http:// หรือ https://" in res.json()["detail"]


def test_create_without_url_field_is_422(client):
    assert client.post("/api/links", json={}).status_code == 422


def test_redirect_307_and_count_click(client):
    code = create(client, "https://example.com/a").json()["code"]

    res = client.get(f"/{code}", follow_redirects=False)

    assert res.status_code == 307
    assert res.headers["location"] == "https://example.com/a"
    assert client.get(f"/api/links/{code}").json()["clicks"] == 1


def test_link_info(client):
    code = create(client).json()["code"]
    body = client.get(f"/api/links/{code}").json()
    assert body["url"] == "https://example.com/hello"
    assert body["clicks"] == 0
    assert body["short_url"] == f"https://sho.rt/{code}"


def test_unknown_code_is_404(client):
    assert client.get("/api/links/nope00").status_code == 404
    assert client.get("/nope00", follow_redirects=False).status_code == 404
