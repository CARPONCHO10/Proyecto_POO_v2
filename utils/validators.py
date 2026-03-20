import re


def validar_email(email: str) -> bool:
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email) is not None


def validar_cedula(cedula: str) -> bool:
    return cedula.isdigit() and 6 <= len(cedula) <= 13
