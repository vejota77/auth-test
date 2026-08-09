"""Criptografia simétrica reversível para dados que o usuário precisa
recuperar em texto claro — diferente de hash de senha (models.py), que é
unidirecional de propósito.

A chave (SECRET_ENCRYPTION_KEY) vem só de variável de ambiente: nunca fica
no banco (dado cifrado com chave guardada ao lado da cifra não protege
nada) nem no git.
"""
import os

from cryptography.fernet import Fernet, InvalidToken


class EncryptionKeyMissing(RuntimeError):
    """SECRET_ENCRYPTION_KEY não definida no ambiente."""


def _get_fernet() -> Fernet:
    key = os.environ.get("SECRET_ENCRYPTION_KEY")
    if not key:
        raise EncryptionKeyMissing(
            "SECRET_ENCRYPTION_KEY não definida. Gere uma com:\n"
            '  python -c "from cryptography.fernet import Fernet; '
            'print(Fernet.generate_key().decode())"\n'
            "e defina no .env (nunca no banco, nunca no git)."
        )
    return Fernet(key.encode("utf-8") if isinstance(key, str) else key)


def encrypt_text(plaintext: str) -> str:
    """Cifra um texto e devolve o ciphertext como string (base64 urlsafe)."""
    token = _get_fernet().encrypt(plaintext.encode("utf-8"))
    return token.decode("utf-8")


def decrypt_text(ciphertext: str) -> str:
    """Decifra um ciphertext gerado por encrypt_text. Levanta ValueError se
    a chave estiver errada ou o dado tiver sido corrompido/adulterado."""
    try:
        plain = _get_fernet().decrypt(ciphertext.encode("utf-8"))
    except InvalidToken as exc:
        raise ValueError(
            "Não foi possível decifrar: chave incorreta ou dado corrompido."
        ) from exc
    return plain.decode("utf-8")
