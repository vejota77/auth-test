from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from extensions import db
from models import ROLE_USER, User
from security import client_ip, dummy_password_check, login_rate_limiter, validate_csrf

bp = Blueprint("auth", __name__)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        validate_csrf()
        username = (request.form.get("username") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        if not username or not email or not password:
            flash("Preencha todos os campos.", "error")
            return render_template("register.html")
        if len(password) < 12 or len(password) > 72:
            flash("Senha deve ter entre 12 e 72 caracteres.", "error")
            return render_template("register.html")

        exists = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()
        if exists:
            flash("Usuário ou e-mail já cadastrado.", "error")
            return render_template("register.html")

        user = User(username=username, email=email, role=ROLE_USER)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash("Cadastro realizado! Faça login.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        validate_csrf()
        login_id = (request.form.get("login_id") or "").strip()
        password = request.form.get("password") or ""

        if not login_rate_limiter.allowed(client_ip(), login_id):
            flash("Usuário ou senha inválidos.", "error")
            return render_template("login.html"), 429

        user = User.query.filter(
            (User.username == login_id) | (User.email == login_id.lower())
        ).first()

        password_ok = user.check_password(password) if user else False
        if user is None:
            dummy_password_check(password)
        if not user or not password_ok:
            flash("Usuário ou senha inválidos.", "error")
            return render_template("login.html")

        # sessão limpa antes de gravar: evita reaproveitar qualquer dado de
        # uma sessão anterior (fixation) numa troca de usuário no mesmo navegador
        session.clear()
        session["user_id"] = user.id
        session.permanent = True
        flash(f"Bem-vindo, {user.username}!", "success")
        return redirect(url_for("main.home"))

    return render_template("login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    validate_csrf()
    session.clear()
    flash("Sessão encerrada.", "success")
    return redirect(url_for("auth.login"))
