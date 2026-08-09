from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from extensions import db
from models import ROLE_USER, User

bp = Blueprint("auth", __name__)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        if not username or not email or not password:
            flash("Preencha todos os campos.", "error")
            return render_template("register.html")
        if len(password) < 6:
            flash("Senha muito curta (mínimo 6 caracteres).", "error")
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
        login_id = (request.form.get("login_id") or "").strip()
        password = request.form.get("password") or ""

        user = User.query.filter(
            (User.username == login_id) | (User.email == login_id.lower())
        ).first()

        if not user or not user.check_password(password):
            flash("Usuário ou senha inválidos.", "error")
            return render_template("login.html")

        # sessão limpa antes de gravar: evita reaproveitar qualquer dado de
        # uma sessão anterior (fixation) numa troca de usuário no mesmo navegador
        session.clear()
        session["user_id"] = user.id
        flash(f"Bem-vindo, {user.username}!", "success")
        return redirect(url_for("main.home"))

    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    flash("Sessão encerrada.", "success")
    return redirect(url_for("auth.login"))
