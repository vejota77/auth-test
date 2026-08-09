from models import User
from tests.conftest import login, register


def test_register_creates_user_with_hashed_password(app, client):
    register(client)
    with app.app_context():
        user = User.query.filter_by(username="alice").first()
        assert user is not None
        assert user.password_hash != "senha123"
        assert user.check_password("senha123")


def test_register_duplicate_username_rejected(client):
    register(client)
    resp = register(client, email="outra@example.com")
    assert "já cadastrado" in resp.get_data(as_text=True)


def test_register_short_password_rejected(client):
    resp = register(client, password="123")
    assert "mínimo 6 caracteres" in resp.get_data(as_text=True)


def test_login_success_redirects_to_home(client):
    register(client)
    resp = login(client)
    assert resp.status_code == 200
    assert "Olá, alice" in resp.get_data(as_text=True)


def test_login_wrong_password_fails(client):
    register(client)
    resp = login(client, password="senhaerrada")
    assert "inválidos" in resp.get_data(as_text=True)


def test_login_unknown_user_fails(client):
    resp = login(client, login_id="ninguem", password="qualquer1")
    assert "inválidos" in resp.get_data(as_text=True)


def test_home_requires_login(client):
    resp = client.get("/", follow_redirects=True)
    assert "Faça login" in resp.get_data(as_text=True)
