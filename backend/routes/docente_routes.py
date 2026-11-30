from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from builders.constructor_horario import DIAS_SEMANA
from routes.seguridad import rol_requerido


def crear_blueprint_docente(docente_service):
    bp = Blueprint(
        "docente",
        __name__,
        url_prefix="/docente"
    )


    @bp.route("/")
    @rol_requerido("docente")
    def inicio():
        return render_template(
            "perfil_docente.html",
            nombre=session["nombre"]
        )


    @bp.route("/horario")
    @rol_requerido("docente")
    def horario():
        franjas, grilla = docente_service.consultar_horario(session["id"])
        return render_template(
            "docente_horario.html",
            nombre=session["nombre"],
            dias=DIAS_SEMANA,
            franjas=franjas,
            grilla=grilla
        )


    @bp.route("/asignaturas")
    @rol_requerido("docente")
    def asignaturas():
        return render_template(
            "docente_asignaturas.html",
            nombre=session["nombre"],
            asignaturas=docente_service.consultar_asignaturas(session["id"])
        )


    @bp.route("/aulas")
    @rol_requerido("docente")
    def aulas():
        return render_template(
            "docente_aulas.html",
            nombre=session["nombre"],
            aulas=docente_service.consultar_aulas(session["id"])
        )


    @bp.route("/disponibilidad")
    @rol_requerido("docente")
    def disponibilidad():
        return render_template(
            "docente_disponibilidad.html",
            nombre=session["nombre"],
            disponibilidad=docente_service.consultar_disponibilidad(session["id"])
        )


    @bp.route("/incidencias", methods=["GET", "POST"])
    @rol_requerido("docente")
    def incidencias():
        error = None
        formulario = {}
        if request.method == "POST":
            formulario = request.form.to_dict()
            try:
                docente_service.reportar_incidencia(
                    session["id"],
                    request.form.get("descripcion", ""),
                    request.form.get("tipo", "")
                )
                flash("Incidencia reportada. El coordinador la revisará.", "ok")
                return redirect(url_for("docente.incidencias"))
            except ValueError as excepcion:
                error = str(excepcion)
        return render_template(
            "docente_incidencias.html",
            nombre=session["nombre"],
            incidencias=docente_service.consultar_incidencias(session["id"]),
            tipos=docente_service.tipos_incidencia(),
            formulario=formulario,
            error=error
        )


    return bp