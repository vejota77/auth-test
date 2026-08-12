from crypto_utils import decrypt_text
from models import Secret
from tests.conftest import login, register


def test_secret_is_stored_encrypted_not_plaintext(app, client):
    register(client)
    login(client)
    original = "minha senha do banco é 1234"
    from tests.conftest import csrf
    client.post(
        "/secrets",
        data={"secret_text": original, "csrf_token": csrf(client, "/secrets")},
        follow_redirects=True,
    )
    with app.app_context():
        entry = Secret.query.first()
        assert entry is not None
        assert entry.ciphertext != original
        assert "1234" not in entry.ciphertext


def test_secret_roundtrip_decrypts_correctly(app, client):
    register(client)
    login(client)
    original = "nota sensível para a entrevista"
    from tests.conftest import csrf
    client.post(
        "/secrets",
        data={"secret_text": original, "csrf_token": csrf(client, "/secrets")},
        follow_redirects=True,
    )
    with app.app_context():
        entry = Secret.query.first()
        assert decrypt_text(entry.ciphertext) == original


def test_secrets_page_shows_only_own_entries(client):
    register(client, username="alice", email="alice@example.com")
    register(client, username="bob", email="bob@example.com")

    login(client, login_id="alice")
    from tests.conftest import csrf
    client.post(
        "/secrets",
        data={"secret_text": "segredo da alice", "csrf_token": csrf(client, "/secrets")},
        follow_redirects=True,
    )
    client.post("/logout", data={"csrf_token": csrf(client, "/")})

    login(client, login_id="bob")
    resp = client.get("/secrets")
    assert "segredo da alice" not in resp.get_data(as_text=True)
