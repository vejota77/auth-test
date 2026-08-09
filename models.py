from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db

ROLE_USER = "user"
ROLE_ADMIN = "admin"


class User(db.Model):
    """
    Representa um usuário no sistema.

    - password_hash: hash unidirecional (werkzeug/scrypt) da senha. Nunca é
      possível recuperar a senha original a partir dele — só comparar.
    - role: 'user' por padrão, 'admin' para contas elevadas. É a fonte única
      de verdade para autorização; nunca é lida de sessão/cookie/formulário
      no momento de decidir acesso (ver decorators.py).
    """

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_USER, server_default=ROLE_USER)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == ROLE_ADMIN

    def __repr__(self) -> str:
        return f"<User {self.username} role={self.role}>"
