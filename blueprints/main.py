from flask import Blueprint, render_template

from decorators import login_required

bp = Blueprint("main", __name__)


@bp.route("/")
@login_required
def home():
    """Dashboard do usuário autenticado. Sem sessão válida, login_required
    manda pro login — não existe mais duplicidade de rota em '/'."""
    return render_template("home.html")
