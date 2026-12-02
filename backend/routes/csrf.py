import hmac
import secrets
from flask import abort, request, session


CAMPO_TOKEN = "csrf_token"
METODOS_SEGUROS = ("GET", "HEAD", "OPTIONS")


def obtener_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


def validar_peticion():
    if request.method in METODOS_SEGUROS:
        return
    esperado = session.get("csrf", "")
    recibido = request.form.get(CAMPO_TOKEN, "")
    if not esperado or not hmac.compare_digest(
        esperado.encode("utf-8"), recibido.encode("utf-8")
    ):
        abort(
            400,
            "El formulario no es válido o la sesión expiró. "
            "Vuelve atrás, recarga la página e inténtalo de nuevo."
        )