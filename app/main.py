from functools import wraps

from flask import Blueprint, abort, render_template, session

main_bp = Blueprint("main", __name__)


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            abort(401)
        return view(*args, **kwargs)

    return wrapped_view


@main_bp.get("/")
def home():
    return render_template("home.html")


@main_bp.get("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", username=session["username"])
