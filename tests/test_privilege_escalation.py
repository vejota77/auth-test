"""O teste mais importante do repo.

Prova que autorização de admin é decidida pelo `role` lido do banco a cada
requisição (via g.user em app.py/before_request) — nunca por algo que o
cliente controla, mesmo se alguém tentar forjar a sessão.
"""
from extensions import db
from models import ROLE_ADMIN, User
from tests.conftest import login, register


def test_regular_user_gets_403_on_admin_panel(client):
    register(client)
    login(client)
    resp = client.get("/admin")
    assert resp.status_code == 403


def test_admin_gets_200_on_admin_panel(app, client):
    register(client)
    with app.app_context():
        user = User.query.filter_by(username="alice").first()
        user.role = ROLE_ADMIN
        db.session.commit()
    login(client)
    resp = client.get("/admin")
    assert resp.status_code == 200
    assert "Painel admin" in resp.get_data(as_text=True)


def test_anonymous_user_redirected_not_403(client):
    """Sem sessão nenhuma, /admin deve mandar pro login, não vazar 403 vs
    404 (evita confirmar pra um atacante não-autenticado que a rota existe
    de um jeito diferente de qualquer outra rota protegida)."""
    resp = client.get("/admin", follow_redirects=True)
    assert "Faça login" in resp.get_data(as_text=True)


def test_forging_session_role_has_no_effect(client):
    """Mesmo injetando 'role' diretamente na sessão do cliente de teste,
    admin_required ignora esse valor: ele lê g.user.role, que
    before_request carregou do banco a partir só do user_id da sessão."""
    register(client)
    login(client)
    with client.session_transaction() as sess:
        sess["role"] = "admin"  # não existe leitura disso em lugar nenhum do código
    resp = client.get("/admin")
    assert resp.status_code == 403
