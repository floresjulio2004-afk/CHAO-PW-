from flask import Blueprint, abort, render_template, session
from builders.constructor_horario import DIAS_SEMANA
from routes.seguridad import rol_requerido


def crear_blueprint_estudiante(estudiante_service):
    bp = Blueprint(
        "estudiante",
        __name__,
        url_prefix="/estudiante"
    )


    @bp.route("/")
    @rol_requerido("estudiante")
    def inicio():
        return render_template(
            "perfil_estudiante.html",
            nombre=session["nombre"]
        )


    @bp.route("/horario")
    @rol_requerido("estudiante")
    def horario():
        franjas, grilla = estudiante_service.consultar_horario(session["id"])
        return render_template(
            "horario.html",
            nombre=session["nombre"],
            dias=DIAS_SEMANA,
            franjas=franjas,
            grilla=grilla
        )


    @bp.route("/clase/<id_clase>")
    @rol_requerido("estudiante")
    def clase(id_clase):
        datos = estudiante_service.consultar_clase(session["id"], id_clase)
        if datos is None:
            abort(404)
        return render_template("clase.html", clase=datos)


    @bp.route("/asignaturas")
    @rol_requerido("estudiante")
    def asignaturas():
        return render_template(
            "estudiante_asignaturas.html",
            nombre=session["nombre"],
            asignaturas=estudiante_service.consultar_asignaturas(session["id"])
        )


    @bp.route("/docentes")
    @rol_requerido("estudiante")
    def docentes():
        return render_template(
            "estudiante_docentes.html",
            nombre=session["nombre"],
            docentes=estudiante_service.consultar_docentes(session["id"])
        )


    @bp.route("/aulas")
    @rol_requerido("estudiante")
    def aulas():
        return render_template(
            "estudiante_aulas.html",
            nombre=session["nombre"],
            aulas=estudiante_service.consultar_aulas(session["id"])
        )


    return bp