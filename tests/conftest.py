import pytest
from cryptography.fernet import Fernet


@pytest.fixture
def app(monkeypatch, tmp_path):
    """App Flask isolada por teste: SQLite em arquivo temporário, chaves
    geradas na hora (nunca reaproveitando nada de produção)."""
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-nao-usar-em-producao")
    monkeypatch.setenv("SECRET_ENCRYPTION_KEY", Fernet.generate_key().decode())
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    monkeypatch.setenv("FLASK_DEBUG", "0")

    from app import create_app
    from security import login_rate_limiter

    login_rate_limiter.reset()
    application = create_app()
    application.config["TESTING"] = True
    yield application
    login_rate_limiter.reset()


@pytest.fixture
def client(app):
    return app.test_client()


def csrf(client, path="/register"):
    client.get(path)
    with client.session_transaction() as sess:
        return sess["csrf_token"]


def register(client, username="alice", email="alice@example.com", password="senha-segura-123"):
    return client.post(
        "/register",
        data={
            "username": username,
            "email": email,
            "password": password,
            "csrf_token": csrf(client),
        },
        follow_redirects=True,
    )


def login(client, login_id="alice", password="senha-segura-123"):
    return client.post(
        "/login",
        data={"login_id": login_id, "password": password, "csrf_token": csrf(client, "/login")},
        follow_redirects=True,
    )
