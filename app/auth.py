from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from .extensions import db
from .models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("Preencha todos os campos.", "error")
        elif len(username) < 3:
            flash("O usuário deve ter ao menos 3 caracteres.", "error")
        elif len(password) < 8:
            flash("A senha deve ter pelo menos 8 caracteres.", "error")
        elif User.query.filter((User.username == username) | (User.email == email)).first():
            flash("Usuário ou e-mail já cadastrado.", "error")
        else:
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Cadastro realizado. Entre para continuar.", "success")
            return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login_id = request.form.get("login_id", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter(
            (User.username == login_id) | (User.email == login_id.lower())
        ).first()

        if user is None or not user.check_password(password):
            flash("Usuário ou senha inválidos.", "error")
            return render_template("login.html"), 401

        session.clear()
        session["user_id"] = user.id
        session["username"] = user.username
        return redirect(url_for("main.dashboard"))

    return render_template("login.html")


@auth_bp.post("/logout")
def logout():
    session.clear()
    flash("Sessão encerrada.", "success")
    return redirect(url_for("main.home"))
