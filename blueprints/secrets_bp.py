"""Nome do arquivo evita colidir com o módulo padrão `secrets` da stdlib."""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from crypto_utils import decrypt_text, encrypt_text
from decorators import login_required
from extensions import db
from models import Secret
from security import validate_csrf

bp = Blueprint("secrets", __name__)


@bp.route("/secrets", methods=["GET", "POST"])
@login_required
def view():
    if request.method == "POST":
        validate_csrf()
        plaintext = (request.form.get("secret_text") or "").strip()
        if not plaintext:
            flash("Digite um texto antes de salvar.", "error")
        else:
            ciphertext = encrypt_text(plaintext)
            db.session.add(Secret(user_id=g.user.id, ciphertext=ciphertext))
            db.session.commit()
            flash("Segredo cifrado e salvo.", "success")
        return redirect(url_for("secrets.view"))

    # Só descifra segredos do próprio dono (filtro por g.user.id, nunca por
    # um id vindo da query string ou de outro lugar controlado pelo cliente).
    own_secrets = (
        Secret.query.filter_by(user_id=g.user.id)
        .order_by(Secret.created_at.desc())
        .all()
    )
    entries = [
        {"id": s.id, "plaintext": decrypt_text(s.ciphertext), "created_at": s.created_at}
        for s in own_secrets
    ]
    return render_template("secrets.html", entries=entries)
