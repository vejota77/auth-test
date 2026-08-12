from tests.conftest import csrf, login, register


def test_security_headers_and_no_external_stylesheet(client):
    response = client.get("/login")
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Referrer-Policy"] == "same-origin"
    assert response.headers["Cache-Control"] == "no-store"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert "unpkg.com" not in response.get_data(as_text=True)


def test_post_without_csrf_is_rejected(client):
    response = client.post("/register", data={"username": "eve"})
    assert response.status_code == 400


def test_logout_is_post_only_and_requires_csrf(client):
    register(client)
    login(client)
    assert client.get("/logout").status_code == 405
    assert client.post("/logout").status_code == 400
    response = client.post("/logout", data={"csrf_token": csrf(client, "/")}, follow_redirects=True)
    assert "Sessão encerrada" in response.get_data(as_text=True)


def test_session_cookie_has_secure_attributes_in_production(monkeypatch, tmp_path):
    monkeypatch.setenv("SECRET_KEY", "x" * 32)
    monkeypatch.setenv("SECRET_ENCRYPTION_KEY", "a" * 44)
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'prod.db'}")
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("FLASK_DEBUG", "0")
    from app import create_app

    app = create_app()
    assert app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert app.config["SESSION_COOKIE_SECURE"] is True
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"


def test_login_rate_limits_both_ip_and_account(client):
    for _ in range(5):
        response = client.post(
            "/login",
            data={
                "login_id": "naoexiste",
                "password": "senha-errada",
                "csrf_token": csrf(client, "/login"),
            },
        )
        assert response.status_code == 200
    response = client.post(
        "/login",
        data={
            "login_id": "naoexiste",
            "password": "senha-errada",
            "csrf_token": csrf(client, "/login"),
        },
    )
    assert response.status_code == 429
