"""Comando administrativo local para promover um usuário a admin.

Uso (não exposto por HTTP, só linha de comando de quem tem acesso ao
servidor/banco):
    flask --app app promote-admin <username>
"""
import click
from flask.cli import with_appcontext

from extensions import db
from models import ROLE_ADMIN, User


@click.command("promote-admin")
@click.argument("username")
@with_appcontext
def promote_admin_command(username: str) -> None:
    user = User.query.filter_by(username=username).first()
    if not user:
        click.echo(f"Usuário '{username}' não encontrado.")
        raise SystemExit(1)
    user.role = ROLE_ADMIN
    db.session.commit()
    click.echo(f"'{username}' agora é admin.")
