from flask import Blueprint, flash, redirect, render_template, session, url_for
from routes.seguridad import rol_requerido


def crear_blueprint_incidencias(coordinador_facade):
    bp = Blueprint(
        "coord_incidencias",
        __name__,
        url_prefix="/coordinador/incidencias"
    )
    servicio = coordinador_facade.incidencias


    @bp.route("/")
    @rol_requerido("coordinador")
    def gestionar():
        return render_template(
            "coordinador_incidencias.html",
            nombre=session["nombre"],
            incidencias=servicio.consultar_todas()
        )


    @bp.route("/<id_incidencia>/avanzar", methods=["POST"])
    @rol_requerido("coordinador")
    def avanzar(id_incidencia):
        try:
            incidencia = servicio.avanzar_estado(id_incidencia)
            flash(
                f"La incidencia ahora está: {incidencia.estado_actual.etiqueta}.",
                "ok"
            )
        except ValueError as excepcion:
            flash(str(excepcion), "error")
        return redirect(url_for("coord_incidencias.gestionar"))


    return bp