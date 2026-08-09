from flask import Blueprint, render_template

from decorators import admin_required
from models import User

bp = Blueprint("admin", __name__)


@bp.route("/admin")
@admin_required
def panel():
    users = User.query.order_by(User.id).all()
    return render_template("admin.html", users=users)
