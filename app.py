import os

from flask import Flask, g, render_template, session

from cli import promote_admin_command
from config import load_config
from extensions import db
from models import User
from security import csrf_token


def create_app() -> Flask:
    app = Flask(__name__)
    load_config(app)
    db.init_app(app)
    app.cli.add_command(promote_admin_command)
    app.jinja_env.globals["csrf_token"] = csrf_token

    with app.app_context():
        os.makedirs(os.path.join(app.root_path, "instance"), exist_ok=True)
        db.create_all()

    register_hooks(app)
    register_blueprints(app)
    return app


def register_hooks(app: Flask) -> None:
    @app.after_request
    def security_headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
        )
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.before_request
    def load_logged_in_user():
        user_id = session.get("user_id")
        g.user = db.session.get(User, user_id) if user_id else None
        if user_id and g.user is None:
            # sessão aponta pra um usuário que não existe mais (ex.: apagado)
            session.clear()

    @app.context_processor
    def inject_user():
        return {"current_user": g.get("user")}

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("403.html"), 403


def register_blueprints(app: Flask) -> None:
    from blueprints.admin import bp as admin_bp
    from blueprints.auth import bp as auth_bp
    from blueprints.main import bp as main_bp
    from blueprints.secrets_bp import bp as secrets_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(secrets_bp)


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()  # só no modo "rodar direto"; testes controlam o próprio env
    app = create_app()
    # host 0.0.0.0 para funcionar tanto local quanto dentro do container do
    # docker-compose; debug nunca vem hardcoded, só de FLASK_DEBUG.
    app.run(host="0.0.0.0", port=5000, debug=app.config.get("DEBUG", False))
