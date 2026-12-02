import os
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, session
from builders.constructor_horario import ConstructorHorario
from factories.registro_fabricas import RegistroFabricas
from models.asignatura import Asignatura
from models.aula import Aula
from models.carrera import Carrera
from models.facultad import Facultad
from models.nivel_educativo import NivelEducativo
from models.paralelo import Paralelo
from models.periodo_academico import PeriodoAcademico
from models.tema import CatalogoTemas
from repositories.catalogo_json_repository import CatalogoJsonRepository
from repositories.configuracion_json_repository import ConfiguracionJsonRepository
from repositories.horario_json_repository import HorarioJsonRepository
from repositories.incidencia_json_repository import IncidenciaJsonRepository
from repositories.usuario_json_repository import UsuarioJsonRepository
from routes.administrador_routes import crear_blueprint_administrador
from routes.coordinador_catalogos_routes import crear_blueprint_catalogos
from routes.coordinador_incidencias_routes import crear_blueprint_incidencias
from routes.coordinador_routes import crear_blueprint_coordinador
from routes.csrf import obtener_token, validar_peticion
from routes.cuenta_routes import crear_blueprint_cuenta
from routes.docente_routes import crear_blueprint_docente
from routes.estudiante_routes import crear_blueprint_estudiante
from routes.seguridad import rol_requerido
from routes.sistema_routes import crear_blueprint_sistema
from routes.tema_routes import crear_blueprint_tema
from services.administrador_service import AdministradorService
from services.asignatura_service import AsignaturaService
from services.aula_service import AulaService
from services.autenticacion_service import AutenticacionService
from services.coordinador_facade import CoordinadorFacade
from services.coordinador_service import CoordinadorService
from services.cuenta_service import CuentaService
from services.docente_service import DocenteService
from services.estudiante_service import EstudianteService
from services.gestor_contrasenas import GestorContrasenas
from services.horario_service import HorarioService
from services.incidencia_service import IncidenciaService
from services.paralelo_service import ParaleloService
from services.periodo_service import PeriodoService
from services.reglas_conflicto import reglas_por_defecto
from services.sistema_service import SistemaService
from services.tema_service import TemaService


RUTA_ENV = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(RUTA_ENV)


app = Flask(
    __name__,
    template_folder="../frontend/templates",
    static_folder="../frontend/static"
)


app.secret_key = os.getenv("SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("La variable SECRET_KEY no está configurada")


RUTA_CATALOGOS = Path(__file__).resolve().parent / "data" / "catalogos.json"
ENDPOINT_PERFIL = {
    "estudiante": "estudiante.inicio",
    "docente": "docente.inicio",
    "coordinador": "coordinador",
    "administrador": "administrador"
}


usuario_repository = UsuarioJsonRepository()
horario_repository = HorarioJsonRepository()
configuracion_repository = ConfiguracionJsonRepository()
incidencia_repository = IncidenciaJsonRepository()
facultad_repository = CatalogoJsonRepository(
    RUTA_CATALOGOS, "facultades", Facultad, "id_facultad"
)
carrera_repository = CatalogoJsonRepository(
    RUTA_CATALOGOS, "carreras", Carrera, "id_carrera"
)
nivel_repository = CatalogoJsonRepository(
    RUTA_CATALOGOS, "niveles", NivelEducativo, "id_nivel"
)
asignatura_repository = CatalogoJsonRepository(
    RUTA_CATALOGOS, "asignaturas", Asignatura, "id_asignatura"
)
aula_repository = CatalogoJsonRepository(
    RUTA_CATALOGOS, "aulas", Aula, "id_aula"
)
paralelo_repository = CatalogoJsonRepository(
    RUTA_CATALOGOS, "paralelos", Paralelo, "id_paralelo"
)
periodo_repository = CatalogoJsonRepository(
    RUTA_CATALOGOS, "periodos", PeriodoAcademico, "id_periodo"
)


gestor_contrasenas = GestorContrasenas()
registro_fabricas = RegistroFabricas.por_defecto()
catalogo_temas = CatalogoTemas.por_defecto()
autenticacion = AutenticacionService(
    usuario_repository,
    gestor_contrasenas
)
cuenta_service = CuentaService(usuario_repository, gestor_contrasenas)
tema_service = TemaService(usuario_repository, catalogo_temas)
horario_service = HorarioService(
    horario_repository,
    asignatura_repository,
    aula_repository,
    usuario_repository,
    reglas_por_defecto()
)
incidencia_service = IncidenciaService(incidencia_repository, usuario_repository)
estudiante_service = EstudianteService(
    usuario_repository=usuario_repository,
    horario_repository=horario_repository,
    asignatura_repository=asignatura_repository,
    aula_repository=aula_repository,
    horario_service=horario_service
)
docente_service = DocenteService(
    horario_repository=horario_repository,
    asignatura_repository=asignatura_repository,
    aula_repository=aula_repository,
    paralelo_repository=paralelo_repository,
    periodo_repository=periodo_repository,
    configuracion_repository=configuracion_repository,
    horario_service=horario_service,
    incidencia_service=incidencia_service
)
administrador_service = AdministradorService(
    usuario_repository=usuario_repository,
    horario_repository=horario_repository,
    incidencia_repository=incidencia_repository,
    facultad_repository=facultad_repository,
    carrera_repository=carrera_repository,
    nivel_repository=nivel_repository,
    paralelo_repository=paralelo_repository
)
sistema_service = SistemaService(
    configuracion_repository=configuracion_repository,
    usuario_repository=usuario_repository,
    horario_repository=horario_repository,
    aula_repository=aula_repository,
    asignatura_repository=asignatura_repository,
    paralelo_repository=paralelo_repository,
    periodo_repository=periodo_repository
)
coordinador_service = CoordinadorService(
    horario_repository=horario_repository,
    aula_repository=aula_repository,
    asignatura_repository=asignatura_repository,
    usuario_repository=usuario_repository,
    paralelo_repository=paralelo_repository,
    periodo_repository=periodo_repository,
    configuracion_repository=configuracion_repository,
    horario_service=horario_service,
    fabrica_constructor=ConstructorHorario
)
asignatura_service = AsignaturaService(asignatura_repository, horario_repository)
aula_service = AulaService(aula_repository, horario_repository)
paralelo_service = ParaleloService(
    paralelo_repository, horario_repository, usuario_repository
)
periodo_service = PeriodoService(periodo_repository, horario_repository)
coordinador_facade = CoordinadorFacade(
    coordinador_service,
    asignatura_service,
    aula_service,
    paralelo_service,
    periodo_service,
    incidencia_service
)


app.register_blueprint(
    crear_blueprint_administrador(
        administrador_service,
        registro_fabricas,
        gestor_contrasenas,
        cuenta_service
    )
)
app.register_blueprint(
    crear_blueprint_sistema(sistema_service)
)
app.register_blueprint(
    crear_blueprint_coordinador(coordinador_facade)
)
app.register_blueprint(
    crear_blueprint_catalogos(coordinador_facade)
)
app.register_blueprint(
    crear_blueprint_incidencias(coordinador_facade)
)
app.register_blueprint(
    crear_blueprint_estudiante(estudiante_service)
)
app.register_blueprint(
    crear_blueprint_docente(docente_service)
)
app.register_blueprint(
    crear_blueprint_cuenta(cuenta_service)
)
app.register_blueprint(
    crear_blueprint_tema(tema_service)
)


@app.before_request
def proteger_peticion():
    if request.endpoint == "static":
        return
    if "id" in session:
        usuario = usuario_repository.obtener_por_id(session["id"])
        if usuario is None or usuario.get("rol") != session.get("rol"):
            session.clear()
        else:
            session["nombre"] = usuario["nombre"]
            session["cedula"] = usuario["cedula"]
            session["correo"] = usuario["correo"]
    validar_peticion()


@app.context_processor
def datos_globales():
    tema = catalogo_temas.obtener_o_defecto(session.get("tema"))
    return {
        "nombre_institucion": sistema_service.consultar_configuracion().nombre_institucion,
        "tema_css": tema.clase_css(),
        "tema_siguiente": catalogo_temas.siguiente(tema.nombre),
        "csrf_token": obtener_token
    }


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        correo = request.form.get("correo", "").strip()
        contrasena = request.form.get("contrasena", "")
        try:
            usuario = autenticacion.iniciar_sesion(
                correo,
                contrasena
            )
            session.clear()
            session["id"] = usuario["id"]
            session["nombre"] = usuario["nombre"]
            session["cedula"] = usuario["cedula"]
            session["correo"] = usuario["correo"]
            session["rol"] = usuario["rol"]
            session["tema"] = tema_service.consultar_tema(usuario["id"])
            return redirect(url_for("perfil"))
        except ValueError:
            error = "Correo o contraseña incorrectos"
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/perfil")
def perfil():
    if "rol" not in session:
        return redirect(url_for("login"))
    if session["rol"] not in ENDPOINT_PERFIL:
        session.clear()
        return redirect(url_for("login"))
    return redirect(url_for(ENDPOINT_PERFIL[session["rol"]]))


@app.route("/coordinador")
@rol_requerido("coordinador")
def coordinador():
    return render_template(
        "perfil_coordinador.html",
        nombre=session["nombre"]
    )


@app.route("/administrador")
@rol_requerido("administrador")
def administrador():
    return render_template(
        "perfil_administrador.html",
        nombre=session["nombre"]
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)