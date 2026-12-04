from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from routes.seguridad import rol_requerido


LONGITUD_MINIMA_CONTRASENA = 8
CAMPOS_POR_ROL = {
    "estudiante": ("id_carrera", "id_nivel", "id_paralelo"),
    "docente": ("especialidad",),
}


def crear_blueprint_administrador(
    administrador_service, registro_fabricas, gestor_contrasenas, cuenta_service
):
    bp = Blueprint("admin_usuarios", __name__, url_prefix="/administrador/usuarios")

    def opciones_formulario():
        return {
            "carreras": administrador_service.consultar_carreras(),
            "niveles": administrador_service.consultar_niveles(),
            "paralelos": administrador_service.consultar_paralelos(),
        }

    def leer_formulario(rol):
        campos = ("nombre", "cedula", "correo", *CAMPOS_POR_ROL.get(rol, ()))
        return {campo: request.form.get(campo, "").strip() for campo in campos}

    @bp.route("/", methods=["GET", "POST"])
    @rol_requerido("administrador")
    def gestionar():
        formulario = {}
        error = None

        if request.method == "POST":
            rol = request.form.get("rol", "").strip().lower()
            datos = leer_formulario(rol)
            formulario = {"rol": rol, **datos}
            contrasena = request.form.get("contrasena", "")

            try:
                fabrica = registro_fabricas.obtener(rol)
                if len(contrasena) < LONGITUD_MINIMA_CONTRASENA:
                    raise ValueError(
                        f"La contraseña debe tener al menos {LONGITUD_MINIMA_CONTRASENA} caracteres."
                    )

                usuario = administrador_service.crear_usuario_desde_fabrica(
                    fabrica=fabrica,
                    contrasena_hash=gestor_contrasenas.generar_hash(contrasena),
                    **datos,
                )
                flash(f"Usuario {usuario['nombre']} creado como {usuario['rol']}.", "ok")
                return redirect(url_for("admin_usuarios.gestionar"))
            except ValueError as excepcion:
                error = str(excepcion)

        usuarios = sorted(
            administrador_service.consultar_usuarios_con_detalle(),
            key=lambda u: (u["rol"], u["nombre"].lower()),
        )
        return render_template(
            "admin_usuarios.html",
            nombre=session["nombre"],
            usuarios=usuarios,
            roles=registro_fabricas.roles(),
            formulario=formulario,
            error=error,
            **opciones_formulario(),
        )

    @bp.route("/<id_usuario>/editar", methods=["GET", "POST"])
    @rol_requerido("administrador")
    def editar(id_usuario):
        usuario = administrador_service.consultar_usuario(id_usuario)
        if usuario is None:
            flash("No se encontró el usuario.", "error")
            return redirect(url_for("admin_usuarios.gestionar"))

        formulario = usuario
        error = None

        if request.method == "POST":
            rol = usuario["rol"]
            datos = leer_formulario(rol)
            formulario = {**usuario, **datos}

            try:
                actualizado = administrador_service.modificar_usuario(
                    id_usuario, registro_fabricas.obtener(rol), **datos
                )
                if actualizado is None:
                    flash("No se encontró el usuario.", "error")
                else:
                    flash(f"Usuario {actualizado['nombre']} actualizado.", "ok")
                return redirect(url_for("admin_usuarios.gestionar"))
            except ValueError as excepcion:
                error = str(excepcion)

        return render_template(
            "admin_usuario_editar.html",
            usuario=usuario,
            formulario=formulario,
            error=error,
            **opciones_formulario(),
        )

    @bp.post("/<id_usuario>/contrasena")
    @rol_requerido("administrador")
    def restablecer_contrasena(id_usuario):
        try:
            cuenta_service.restablecer_contrasena(
                id_usuario, request.form.get("nueva_contrasena", "")
            )
            flash("Contraseña restablecida.", "ok")
            return redirect(url_for("admin_usuarios.gestionar"))
        except ValueError as excepcion:
            flash(str(excepcion), "error")
            return redirect(url_for("admin_usuarios.editar", id_usuario=id_usuario))

    @bp.post("/<id_usuario>/eliminar")
    @rol_requerido("administrador")
    def eliminar(id_usuario):
        if id_usuario == session.get("id"):
            flash("No puedes eliminar tu propia cuenta.", "error")
        else:
            try:
                if administrador_service.eliminar_usuario(id_usuario):
                    flash("Usuario eliminado.", "ok")
                else:
                    flash("No se encontró el usuario.", "error")
            except ValueError as excepcion:
                flash(str(excepcion), "error")

        return redirect(url_for("admin_usuarios.gestionar"))

    return bp