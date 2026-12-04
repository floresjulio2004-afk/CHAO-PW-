from collections import Counter
from models.configuracion import Configuracion


class SistemaService:
    def __init__(self, configuracion_repository, usuario_repository, horario_repository, aula_repository, asignatura_repository, paralelo_repository, periodo_repository):
        self.__configuracion_repository = configuracion_repository
        self.__usuario_repository = usuario_repository
        self.__horario_repository = horario_repository
        self.__aula_repository = aula_repository
        self.__asignatura_repository = asignatura_repository
        self.__paralelo_repository = paralelo_repository
        self.__periodo_repository = periodo_repository


    def consultar_configuracion(self):
        return self.__configuracion_repository.obtener()


    def modificar_configuracion(self, nombre_institucion, hora_inicio_clases, hora_fin_clases):
        configuracion = Configuracion(
            nombre_institucion,
            hora_inicio_clases,
            hora_fin_clases
        )
        return self.__configuracion_repository.guardar(configuracion)


    def consultar_informacion(self):
        usuarios = self.__usuario_repository.obtener_todos()
        por_rol = Counter(usuario.get("rol") for usuario in usuarios)
        periodos = self.__periodo_repository.obtener_todos()
        activos = [periodo.nombre for periodo in periodos if periodo.estado == "activo"]
        return {
            "Estudiantes": por_rol.get("estudiante", 0),
            "Docentes": por_rol.get("docente", 0),
            "Coordinadores": por_rol.get("coordinador", 0),
            "Administradores": por_rol.get("administrador", 0),
            "Horarios creados": len(self.__horario_repository.obtener_todos()),
            "Aulas": len(self.__aula_repository.obtener_todos()),
            "Asignaturas": len(self.__asignatura_repository.obtener_todos()),
            "Paralelos": len(self.__paralelo_repository.obtener_todos()),
            "Períodos académicos": len(periodos),
            "Período activo": ", ".join(activos) if activos else "Ninguno"
        }