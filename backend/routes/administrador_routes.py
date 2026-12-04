from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from models.usuario import Usuario
from routes.seguridad import rol_requerido


LONGITUD_MINIMA_CONTRASENA = 8


<<<<<<< HEAD
def crear_blueprint_administrador(administrador_service, registro_fabricas, gestor_contrasenas):
    bp = Blueprint("admin_usuarios", __name__, url_prefix="/administrador/usuarios")

    def opciones_formulario():
        return dict(
=======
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
>>>>>>> 883dc8d4547aff08066b788f86080a46950bbc02
            roles=registro_fabricas.roles(),
            carreras=administrador_service.consultar_carreras(),
            niveles=administrador_service.consultar_niveles(),
            paralelos=administrador_service.consultar_paralelos(),
            temas=Usuario.TEMAS,
            minimo_contrasena=LONGITUD_MINIMA_CONTRASENA,
        )

    def leer_contrasena(obligatoria):
        contrasena = request.form.get("contrasena", "")
        if not contrasena and not obligatoria:
            return None
        if len(contrasena) < LONGITUD_MINIMA_CONTRASENA:
            raise ValueError(f"La contraseña debe tener al menos {LONGITUD_MINIMA_CONTRASENA} caracteres.")
        return gestor_contrasenas.generar_hash(contrasena)

<<<<<<< HEAD
    def leer_formulario():
        return {campo: valor for campo, valor in request.form.items()
                if campo not in ("contrasena", "csrf_token")}

    @bp.route("/", methods=["GET", "POST"])
    @rol_requerido("administrador")
    def gestionar():
        formulario = {}
        error = None
        if request.method == "POST":
            formulario = leer_formulario()
            rol = formulario.get("rol", "").strip().lower()
            try:
                fabrica = registro_fabricas.obtener(rol)
                campos = administrador_service.CAMPOS_POR_ROL.get(rol, ())
                usuario = administrador_service.crear_usuario_desde_fabrica(
                    fabrica, formulario.get("nombre", ""), formulario.get("cedula", ""),
                    formulario.get("correo", ""), leer_contrasena(obligatoria=True),
                    tema=formulario.get("tema", "claro"),
                    **{campo: formulario.get(campo, "").strip() for campo in campos}
                )
                flash(f"Usuario {usuario['nombre']} creado como {usuario['rol']}.", "ok")
                return redirect(url_for("admin_usuarios.gestionar"))
            except ValueError as excepcion:
                error = str(excepcion)

        usuarios = sorted(administrador_service.consultar_usuarios_con_detalle(),
                          key=lambda u: (u["rol"], u["nombre"].lower()))
        return render_template(
            "admin_usuarios.html", nombre=session["nombre"], usuarios=usuarios,
            formulario=formulario, error=error, **opciones_formulario()
        )

=======
>>>>>>> 883dc8d4547aff08066b788f86080a46950bbc02
    @bp.route("/<id_usuario>/editar", methods=["GET", "POST"])
    @rol_requerido("administrador")
    def editar(id_usuario):
        usuario = administrador_service.consultar_usuario(id_usuario)
        if usuario is None:
<<<<<<< HEAD
            abort(404)
        formulario = usuario
        error = None
        if request.method == "POST":
            datos = leer_formulario()
            formulario = {**usuario, **datos, "rol": usuario["rol"]}
            try:
                actualizado = administrador_service.modificar_usuario(
                    id_usuario, datos, contrasena_hash=leer_contrasena(obligatoria=False)
                )
                if actualizado is None:
                    abort(404)
                flash("Usuario actualizado.", "ok")
=======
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
>>>>>>> 883dc8d4547aff08066b788f86080a46950bbc02
                return redirect(url_for("admin_usuarios.gestionar"))
            except ValueError as excepcion:
                error = str(excepcion)
        return render_template(
<<<<<<< HEAD
            "admin_usuario_editar.html", formulario=formulario,
            error=error, **opciones_formulario()
        )

    @bp.post("/<id_usuario>/eliminar")
    @rol_requerido("administrador")
    def eliminar(id_usuario):
        try:
            if administrador_service.eliminar_usuario(id_usuario, session["id"]):
                flash("Usuario eliminado.", "ok")
            else:
                flash("No se encontró el usuario.", "error")
        except ValueError as excepcion:
            flash(str(excepcion), "error")
=======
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
>>>>>>> 883dc8d4547aff08066b788f86080a46950bbc02
        return redirect(url_for("admin_usuarios.gestionar"))

    return bp