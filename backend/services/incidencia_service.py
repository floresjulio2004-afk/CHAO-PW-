import uuid
from datetime import datetime
from models.incidencia import Incidencia, TIPOS_INCIDENCIA


class IncidenciaService:
    def __init__(self, incidencia_repository, usuario_repository):
        self.__incidencia_repository = incidencia_repository
        self.__usuario_repository = usuario_repository


    def tipos(self):
        return list(TIPOS_INCIDENCIA)


    def reportar(self, id_docente, descripcion, tipo):
        docente = self.__usuario_repository.obtener_por_id(id_docente)
        if not docente or docente.get("rol") != "docente":
            raise ValueError("Solo un docente puede reportar incidencias.")
        # Al crear el objeto, los setters validan descripción y tipo.
        incidencia = Incidencia(
            f"INC-{uuid.uuid4()}",
            id_docente,
            descripcion,
            datetime.now(),
            tipo
        )
        return self.__incidencia_repository.guardar(incidencia)


    def consultar_de_docente(self, id_docente):
        incidencias = self.__incidencia_repository.obtener_por_docente(id_docente)
        return self.__vistas(incidencias)


    def consultar_todas(self):
        return self.__vistas(self.__incidencia_repository.obtener_todos())


    def avanzar_estado(self, id_incidencia):
        incidencia = self.__incidencia_repository.obtener_por_id(id_incidencia)
        if incidencia is None:
            raise ValueError("No se encontró la incidencia.")
        incidencia.avanzar()  # Si ya está resuelta, lanza ValueError.
        return self.__incidencia_repository.actualizar(incidencia)

    def __vistas(self, incidencias):
        docentes = {
            usuario["id_usuario"]: usuario["nombre"]
            for usuario in self.__usuario_repository.obtener_todos()
            if usuario.get("rol") == "docente"
        }
        vistas = [
            {
                "id": incidencia.id_incidencia,
                "docente": docentes.get(incidencia.id_docente, "Docente no registrado"),
                "tipo": incidencia.tipo.capitalize(),
                "descripcion": incidencia.descripcion,
                "fecha": incidencia.fecha.strftime("%d/%m/%Y %H:%M"),
                "orden": incidencia.fecha.isoformat(),
                "estado": incidencia.estado,
                "estado_etiqueta": incidencia.estado_actual.etiqueta,
                "accion": incidencia.estado_actual.accion
            }
            for incidencia in incidencias
        ]
        vistas.sort(key=lambda vista: vista["orden"], reverse=True)
        vistas.sort(key=lambda vista: vista["estado"] == "resuelta")
        return vistas