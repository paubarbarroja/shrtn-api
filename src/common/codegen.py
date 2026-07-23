import secrets

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def generate_code(length: int = 6) -> str:
    """Genera un código corto aleatorio en base62 (sin ambigüedad de casing:
    se usa el alfabeto completo porque las URLs son case-sensitive)."""
    return "".join(secrets.choice(ALPHABET) for _ in range(length))
