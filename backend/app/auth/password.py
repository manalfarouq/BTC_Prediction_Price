"""Hachage des mots de passe des utilisateurs (Argon2)"""
import hmac

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def is_hashed(stored: str) -> bool:
    return stored.startswith("$argon2")


def verify_password(password: str, stored: str) -> bool:
    if not is_hashed(stored):
        # Ancien compte enregistré en clair : converti à la prochaine connexion
        return hmac.compare_digest(password.encode(), stored.encode())
    try:
        return _hasher.verify(stored, password)
    except (VerificationError, InvalidHashError):
        return False
