from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from routes.seguridad import rol_requerido


def crear_blueprint_catalogos(coordinador_facade):
    bp = Blueprint(
        "coord_catalogos",
        __name__,
        url_prefix="/coordinador/catalogos"
    )


    def obtener_servicio(clave):
        servicio = coordinador_facade.catalogo(clave)
        if servicio is None:
            abort(404)
        return servicio


    @bp.route("/<clave>/", methods=["GET", "POST"])
    @rol_requerido("coordinador")
    def gestionar(clave):
        servicio = obtener_servicio(clave)
        error = None
        formulario = {}
        if request.method == "POST":
            formulario = request.form.to_dict()
            try:
                servicio.crear(request.form)
                flash(f"Registro creado en {servicio.nombre_plural}.", "ok")
                return redirect(url_for("coord_catalogos.gestionar", clave=clave))
            except ValueError as excepcion:
                error = str(excepcion)
        return render_template(
            "coordinador_catalogo.html",
            nombre=session["nombre"],
            clave=clave,
            servicio=servicio,
            registros=servicio.listar(),
            formulario=formulario,
            error=error
        )


    @bp.route("/<clave>/<id_registro>/editar", methods=["GET", "POST"])
    @rol_requerido("coordinador")
    def editar(clave, id_registro):
        servicio = obtener_servicio(clave)
        registro = servicio.obtener(id_registro)
        if registro is None:
            flash("No se encontró el registro.", "error")
            return redirect(url_for("coord_catalogos.gestionar", clave=clave))
        error = None
        formulario = registro
        if request.method == "POST":
            formulario = {**registro, **request.form.to_dict()}
            try:
                servicio.modificar(id_registro, request.form)
                flash("Registro actualizado.", "ok")
                return redirect(url_for("coord_catalogos.gestionar", clave=clave))
            except ValueError as excepcion:
                error = str(excepcion)
        return render_template(
            "coordinador_catalogo_editar.html",
            clave=clave,
            servicio=servicio,
            registro=registro,
            formulario=formulario,
            error=error
        )


    @bp.route("/<clave>/<id_registro>/eliminar", methods=["POST"])
    @rol_requerido("coordinador")
    def eliminar(clave, id_registro):
        servicio = obtener_servicio(clave)
        try:
            if servicio.eliminar(id_registro):
                flash("Registro eliminado.", "ok")
            else:
                flash("No se encontró el registro.", "error")
        except ValueError as excepcion:
            flash(str(excepcion), "error")
        return redirect(url_for("coord_catalogos.gestionar", clave=clave))


    return bp