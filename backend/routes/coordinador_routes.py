from itertools import zip_longest
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from builders.constructor_horario import DIAS_SEMANA
from routes.seguridad import rol_requerido


NUMERO_FILAS_SESION = 3
CAMPOS_FILA = ("dia", "hora_inicio", "hora_fin", "aula")


def crear_blueprint_coordinador(coordinador_facade):
    bp = Blueprint(
        "coord_horarios",
        __name__,
        url_prefix="/coordinador/horarios"
    )
    servicio = coordinador_facade.horarios


    def fila_vacia():
        return {campo: "" for campo in CAMPOS_FILA}


    def completar_filas(filas):
        filas = list(filas)
        while len(filas) < NUMERO_FILAS_SESION:
            filas.append(fila_vacia())
        return filas


    def leer_filas(formulario):
        columnas = [formulario.getlist(campo) for campo in CAMPOS_FILA]
        filas = [
            {campo: valor.strip() for campo, valor in zip(CAMPOS_FILA, valores)}
            for valores in zip_longest(*columnas, fillvalue="")
        ]
        return completar_filas(filas)


    def leer_datos(formulario, filas):
        return {
            "id_asignatura": formulario.get("id_asignatura", ""),
            "id_paralelo": formulario.get("id_paralelo", ""),
            "id_periodo": formulario.get("id_periodo", ""),
            "id_docente": formulario.get("id_docente", ""),
            "observacion": formulario.get("observacion", ""),
            "tiempos": [
                {
                    "dia": fila["dia"],
                    "hora_inicio": fila["hora_inicio"],
                    "hora_fin": fila["hora_fin"],
                    "id_aula": fila["aula"]
                }
                for fila in filas
                if any(fila.values())
            ]
        }


    def mostrar(plantilla, formulario, error, boton, **extra):
        return render_template(
            plantilla,
            nombre=session["nombre"],
            dias=DIAS_SEMANA,
            formulario=formulario,
            error=error,
            boton=boton,
            **coordinador_facade.datos_formulario_horario(),
            **extra
        )


    @bp.route("/", methods=["GET", "POST"])
    @rol_requerido("coordinador")
    def gestionar():
        error = None
        formulario = {"filas": completar_filas([])}
        if request.method == "POST":
            filas = leer_filas(request.form)
            formulario = request.form.to_dict()
            formulario["filas"] = filas
            try:
                servicio.generar_horario(leer_datos(request.form, filas))
                flash("Horario creado correctamente.", "ok")
                return redirect(url_for("coord_horarios.gestionar"))
            except ValueError as excepcion:
                error = str(excepcion)
        return mostrar(
            "coordinador_horarios.html",
            formulario,
            error,
            "Crear horario",
            horarios=servicio.consultar_horarios()
        )


    @bp.route("/<id_horario>/editar", methods=["GET", "POST"])
    @rol_requerido("coordinador")
    def editar(id_horario):
        horario = servicio.consultar_horario(id_horario)
        if horario is None:
            flash("No se encontró el horario.", "error")
            return redirect(url_for("coord_horarios.gestionar"))
        error = None
        formulario = dict(horario)
        filas_actuales = [
            {
                "dia": tiempo["dia"],
                "hora_inicio": tiempo["hora_inicio"],
                "hora_fin": tiempo["hora_fin"],
                "aula": tiempo["id_aula"]
            }
            for tiempo in horario["tiempos"]
        ]
       
        formulario["filas"] = completar_filas(filas_actuales + [fila_vacia()])
        if request.method == "POST":
            filas = leer_filas(request.form)
            formulario = request.form.to_dict()
            formulario["filas"] = filas
            try:
                servicio.modificar_horario(
                    id_horario,
                    leer_datos(request.form, filas)
                )
                flash("Horario actualizado.", "ok")
                return redirect(url_for("coord_horarios.gestionar"))
            except ValueError as excepcion:
                error = str(excepcion)
        return mostrar(
            "coordinador_horario_editar.html",
            formulario,
            error,
            "Guardar cambios",
            id_horario=id_horario
        )


    @bp.route("/<id_horario>/eliminar", methods=["POST"])
    @rol_requerido("coordinador")
    def eliminar(id_horario):
        if servicio.eliminar_horario(id_horario):
            flash("Horario eliminado.", "ok")
        else:
            flash("No se encontró el horario.", "error")
        return redirect(url_for("coord_horarios.gestionar"))


    return bp