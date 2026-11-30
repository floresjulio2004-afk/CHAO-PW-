from datetime import datetime
from models.estado_incidencia import estado_desde_nombre


TIPOS_INCIDENCIA = ("aula", "horario", "equipo", "otro")
LONGITUD_MAXIMA_DESCRIPCION = 500


class Incidencia:
    def __init__(self, id_incidencia, id_docente, descripcion, fecha, tipo, estado="pendiente"):
        self.id_incidencia = id_incidencia
        self.id_docente = id_docente
        self.descripcion = descripcion
        self.fecha = fecha
        self.tipo = tipo
        self.estado = estado


    @property
    def id_incidencia(self):
        return self.__id_incidencia


    @id_incidencia.setter
    def id_incidencia(self, id_incidencia):
        if id_incidencia is None or not str(id_incidencia).strip():
            raise ValueError("El ID de la incidencia no puede quedar vacío.")
        self.__id_incidencia = str(id_incidencia).strip()


    @property
    def id_docente(self):
        return self.__id_docente


    @id_docente.setter
    def id_docente(self, id_docente):
        if id_docente is None or not str(id_docente).strip():
            raise ValueError("La incidencia debe pertenecer a un docente.")
        self.__id_docente = str(id_docente).strip()


    @property
    def descripcion(self):
        return self.__descripcion


    @descripcion.setter
    def descripcion(self, descripcion):
        if not isinstance(descripcion, str) or not descripcion.strip():
            raise ValueError("La descripción no puede quedar vacía.")
        descripcion = descripcion.strip()
        if len(descripcion) > LONGITUD_MAXIMA_DESCRIPCION:
            raise ValueError(
                f"La descripción no puede superar los {LONGITUD_MAXIMA_DESCRIPCION} caracteres."
            )
        self.__descripcion = descripcion


    @property
    def fecha(self):
        return self.__fecha


    @fecha.setter
    def fecha(self, fecha):
        if isinstance(fecha, datetime):
            self.__fecha = fecha
            return
        if not isinstance(fecha, str):
            raise ValueError("La fecha debe ser válida.")
        try:
            self.__fecha = datetime.fromisoformat(fecha)
        except ValueError:
            raise ValueError("La fecha debe tener un formato válido.")


    @property
    def tipo(self):
        return self.__tipo


    @tipo.setter
    def tipo(self, tipo):
        if not isinstance(tipo, str) or tipo.strip().lower() not in TIPOS_INCIDENCIA:
            raise ValueError("Elige un tipo de incidencia válido.")
        self.__tipo = tipo.strip().lower()


    @property
    def estado(self):
        return self.__estado


    @estado.setter
    def estado(self, estado):
        self.__estado = estado_desde_nombre(estado).nombre


    @property
    def estado_actual(self):
        return estado_desde_nombre(self.__estado)


    def avanzar(self):
        self.__estado = self.estado_actual.siguiente().nombre