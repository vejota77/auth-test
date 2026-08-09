"""Decorators de autorização.

O ponto central deste repo: autorização nunca confia em dado vindo do
cliente (formulário, cookie, header). A sessão guarda só o `user_id`; a cada
requisição, `g.user` é recarregado do banco em app.py (`before_request`), e
é esse valor fresco — não algo que o cliente possa forjar — que decide
acesso.
"""
from functools import wraps

from flask import abort, flash, g, redirect, url_for

from models import ROLE_ADMIN


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            flash("Faça login para continuar.", "error")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            flash("Faça login para continuar.", "error")
            return redirect(url_for("auth.login"))
        # Re-verificação server-side: g.user.role veio do banco nesta mesma
        # requisição (before_request, em app.py), nunca de sessão/cookie/form.
        # É essa checagem — não a existência de um link visível no menu — que
        # bloqueia escalação de privilégio.
        if g.user.role != ROLE_ADMIN:
            abort(403)
        return view(*args, **kwargs)

    return wrapped
