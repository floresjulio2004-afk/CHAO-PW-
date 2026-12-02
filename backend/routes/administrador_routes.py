from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from routes.seguridad import rol_requerido


LONGITUD_MINIMA_CONTRASENA = 8
CAMPOS_ADICIONALES = ("id_carrera", "id_nivel", "id_paralelo", "especialidad")


def crear_blueprint_administrador(administrador_service, registro_fabricas, gestor_contrasenas, cuenta_service):
    bp = Blueprint(
        "admin_usuarios",
        __name__,
        url_prefix="/administrador/usuarios"
    )


    def listar_usuarios():
        return sorted(
            administrador_service.consultar_usuarios_con_detalle(),
            key=lambda u: (str(u.get("rol", "")), str(u.get("nombre", "")).lower())
        )


    def leer_datos_adicionales(formulario):
        return {
            campo: formulario.get(campo, "").strip()
            for campo in CAMPOS_ADICIONALES
            if formulario.get(campo, "").strip()
        }


    def crear_desde_formulario(formulario):
        contrasena = formulario.get("contrasena", "")
        if len(contrasena) < LONGITUD_MINIMA_CONTRASENA:
            raise ValueError(f"La contraseña debe tener al menos {LONGITUD_MINIMA_CONTRASENA} caracteres.")
        fabrica = registro_fabricas.obtener(formulario.get("rol", ""))
        return administrador_service.crear_usuario_desde_fabrica(
            fabrica,
            formulario.get("nombre", ""),
            formulario.get("cedula", ""),
            formulario.get("correo", ""),
            gestor_contrasenas.generar_hash(contrasena),
            **leer_datos_adicionales(formulario)
        )


    @bp.route("/", methods=["GET", "POST"])
    @rol_requerido("administrador")
    def gestionar():
        error = None
        formulario = {}
        if request.method == "POST":
            formulario = request.form.to_dict()
            try:
                usuario = crear_desde_formulario(formulario)
                flash(
                    f"Usuario {usuario['nombre']} creado como {usuario['rol']}.",
                    "ok"
                )
                return redirect(url_for("admin_usuarios.gestionar"))
            except ValueError as excepcion:
                error = str(excepcion)
        return render_template(
            "admin_usuarios.html",
            nombre=session["nombre"],
            usuarios=listar_usuarios(),
            roles=registro_fabricas.roles(),
            carreras=administrador_service.consultar_carreras(),
            niveles=administrador_service.consultar_niveles(),
            paralelos=administrador_service.consultar_paralelos(),
            formulario=formulario,
            error=error
        )


    @bp.route("/<id_usuario>/editar", methods=["GET", "POST"])
    @rol_requerido("administrador")
    def editar(id_usuario):
        usuario = administrador_service.consultar_usuario(id_usuario)
        if usuario is None:
            flash("No se encontró el usuario.", "error")
            return redirect(url_for("admin_usuarios.gestionar"))
        error = None
        formulario = usuario
        if request.method == "POST":
            formulario = {**usuario, **request.form.to_dict()}
            try:
                actualizado = administrador_service.modificar_usuario(
                    id_usuario,
                    registro_fabricas.obtener(usuario["rol"]),
                    request.form.get("nombre", ""),
                    request.form.get("cedula", ""),
                    request.form.get("correo", ""),
                    **leer_datos_adicionales(request.form)
                )
                flash(f"Usuario {actualizado['nombre']} actualizado.", "ok")
                return redirect(url_for("admin_usuarios.gestionar"))
            except ValueError as excepcion:
                error = str(excepcion)
        return render_template(
            "admin_usuario_editar.html",
            usuario=usuario,
            carreras=administrador_service.consultar_carreras(),
            niveles=administrador_service.consultar_niveles(),
            paralelos=administrador_service.consultar_paralelos(),
            formulario=formulario,
            error=error
        )


    @bp.route("/<id_usuario>/contrasena", methods=["POST"])
    @rol_requerido("administrador")
    def restablecer_contrasena(id_usuario):
        try:
            cuenta_service.restablecer_contrasena(
                id_usuario,
                request.form.get("nueva_contrasena", "")
            )
            flash("Contraseña restablecida.", "ok")
            return redirect(url_for("admin_usuarios.gestionar"))
        except ValueError as excepcion:
            flash(str(excepcion), "error")
            return redirect(url_for("admin_usuarios.editar", id_usuario=id_usuario))


    @bp.route("/<id_usuario>/eliminar", methods=["POST"])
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