"""Controles locais de requisições para o pequeno demo Flask.

O limitador é deliberadamente simples e por processo: protege o app de
tentativas triviais, mas uma implantação com múltiplos workers deve trocá-lo
por Redis ou serviço equivalente compartilhado.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import time
from collections import defaultdict, deque

from flask import abort, current_app, request, session


class LoginRateLimiter:
    def __init__(self) -> None:
        self._attempts: dict[str, deque[float]] = defaultdict(deque)

    def _prune(self, now: float, window: int) -> None:
        for key in list(self._attempts):
            entries = self._attempts[key]
            while entries and now - entries[0] >= window:
                entries.popleft()
            if not entries:
                del self._attempts[key]

    def allowed(self, ip: str, account: str) -> bool:
        now = time.monotonic()
        window = current_app.config["LOGIN_RATE_WINDOW_SECONDS"]
        limit = current_app.config["LOGIN_RATE_LIMIT"]
        self._prune(now, window)
        keys = (f"ip:{ip}", f"account:{account.casefold()}")
        if any(len(self._attempts[key]) >= limit for key in keys):
            return False
        for key in keys:
            self._attempts[key].append(now)
        return True

    def reset(self) -> None:
        self._attempts.clear()


login_rate_limiter = LoginRateLimiter()


def csrf_token() -> str:
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def validate_csrf() -> None:
    supplied = request.form.get("csrf_token", "")
    expected = session.get("csrf_token", "")
    if not expected or not hmac.compare_digest(supplied, expected):
        abort(400, "Token CSRF inválido ou ausente.")


def client_ip() -> str:
    # Não confiar em X-Forwarded-For aqui: só proxy explicitamente configurado
    # deve ser capaz de informar o IP real.
    return request.remote_addr or "unknown"


def dummy_password_check(password: str) -> None:
    """Custo constante aproximado quando não há usuário, evitando enumeração."""
    hashlib.scrypt(password.encode("utf-8"), salt=b"auth-test-dummy-salt", n=2**14, r=8, p=1)
