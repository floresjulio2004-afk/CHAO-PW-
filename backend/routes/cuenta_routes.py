from flask import Blueprint, render_template, request, session
from routes.seguridad import login_requerido


def crear_blueprint_cuenta(cuenta_service):
    bp = Blueprint(
        "cuenta",
        __name__,
        url_prefix="/cuenta"
    )


    @bp.route("/contrasena", methods=["GET", "POST"])
    @login_requerido
    def contrasena():
        error = None
        exito = None
        if request.method == "POST":
            try:
                cuenta_service.cambiar_contrasena(
                    session["id"],
                    request.form.get("actual", ""),
                    request.form.get("nueva", ""),
                    request.form.get("confirmacion", "")
                )
                exito = "Contraseña actualizada."
            except ValueError as excepcion:
                error = str(excepcion)
        return render_template(
            "cuenta_contrasena.html",
            nombre=session["nombre"],
            error=error,
            exito=exito
        )


    return bp