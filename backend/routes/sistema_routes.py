from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from routes.seguridad import rol_requerido


def crear_blueprint_sistema(sistema_service):
    bp = Blueprint(
        "admin_sistema",
        __name__,
        url_prefix="/administrador/sistema"
    )


    @bp.route("/", methods=["GET", "POST"])
    @rol_requerido("administrador")
    def gestionar():
        error = None
        configuracion = sistema_service.consultar_configuracion()
        formulario = {
            "nombre_institucion": configuracion.nombre_institucion,
            "hora_inicio_clases": configuracion.hora_inicio_clases,
            "hora_fin_clases": configuracion.hora_fin_clases
        }
        if request.method == "POST":
            formulario = request.form.to_dict()
            try:
                sistema_service.modificar_configuracion(
                    formulario.get("nombre_institucion", ""),
                    formulario.get("hora_inicio_clases", ""),
                    formulario.get("hora_fin_clases", "")
                )
                flash("Configuración guardada.", "ok")
                return redirect(url_for("admin_sistema.gestionar"))
            except ValueError as excepcion:
                error = str(excepcion)
        return render_template(
            "admin_sistema.html",
            nombre=session["nombre"],
            informacion=sistema_service.consultar_informacion(),
            formulario=formulario,
            error=error
        )


    return bp