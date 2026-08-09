"""Decorators de autorização.

O ponto central deste repo: autorização nunca confia em dado vindo do
cliente (formulário, cookie, header). A sessão guarda só o `user_id`; a cada
requisição, `g.user` é recarregado do banco em app.py (`before_request`), e
é esse valor fresco — não algo que o cliente possa forjar — que decide
acesso.
"""
from functools import wraps

from flask import flash, g, redirect, url_for


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            flash("Faça login para continuar.", "error")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped
