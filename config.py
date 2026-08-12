"""Configuração da aplicação, lida inteiramente de variáveis de ambiente.

Nenhum segredo tem valor padrão hardcoded aqui. Se SECRET_KEY não estiver
definida, a aplicação recusa subir em vez de cair para um valor fixo e
inseguro (era exatamente o bug do v0: SECRET_KEY cravada no código e
versionada no git).
"""
import os
from datetime import timedelta


class ConfigError(RuntimeError):
    """Variável de ambiente obrigatória ausente ou inválida."""


def _bool_env(name: str, default: str = "0") -> bool:
    return os.environ.get(name, default).strip().lower() in {"1", "true", "yes", "on"}


def load_config(app) -> None:
    secret_key = os.environ.get("SECRET_KEY")
    if not secret_key:
        raise ConfigError(
            "SECRET_KEY não definida no ambiente. Copie .env.example para .env "
            "e gere uma chave própria com:\n"
            '  python -c "import secrets; print(secrets.token_hex(32))"'
        )
    app.config["SECRET_KEY"] = secret_key

    environment = os.environ.get("APP_ENV", "development").strip().lower()
    is_production = environment == "production"
    if is_production and len(secret_key) < 32:
        raise ConfigError("SECRET_KEY deve ter ao menos 32 caracteres em produção.")

    basedir = os.path.abspath(os.path.dirname(__file__))
    default_sqlite = "sqlite:///" + os.path.join(basedir, "instance", "auth.db")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", default_sqlite)
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # debug=True nunca é o padrão — precisa ser ligado explicitamente via env.
    app.config["DEBUG"] = _bool_env("FLASK_DEBUG", "0")
    if is_production and app.config["DEBUG"]:
        raise ConfigError("FLASK_DEBUG não pode estar ativo em produção.")

    # Cookies não carregam dados de autorização; ainda assim recebem a postura
    # adequada para reduzir roubo e envio cross-site indevido.
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=is_production,
        SESSION_REFRESH_EACH_REQUEST=False,
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        LOGIN_RATE_LIMIT=5,
        LOGIN_RATE_WINDOW_SECONDS=15 * 60,
    )
