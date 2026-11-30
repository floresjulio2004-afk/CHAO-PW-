from pathlib import Path
from models.incidencia import Incidencia
from repositories.almacen_json import AlmacenJson
from repositories.incidencia_repository import IncidenciaRepository


class IncidenciaJsonRepository(IncidenciaRepository):
    def __init__(self, ruta_archivo=None):
        if ruta_archivo is None:
            ruta_archivo = (
                Path(__file__).resolve().parent.parent
                / "data"
                / "incidencias.json"
            )
        self.__almacen = AlmacenJson(ruta_archivo, list)


    @staticmethod
    def __a_incidencia(registro):
        return Incidencia(
            registro["id_incidencia"],
            registro["id_docente"],
            registro["descripcion"],
            registro["fecha"],
            registro["tipo"],
            registro.get("estado", "pendiente")
        )


    @staticmethod
    def __a_registro(incidencia):
        return {
            "id_incidencia": incidencia.id_incidencia,
            "id_docente": incidencia.id_docente,
            "descripcion": incidencia.descripcion,
            "fecha": incidencia.fecha.isoformat(timespec="seconds"),
            "tipo": incidencia.tipo,
            "estado": incidencia.estado
        }


    def obtener_todos(self):
        return [
            self.__a_incidencia(registro)
            for registro in self.__almacen.leer()
        ]


    def obtener_por_id(self, id_incidencia):
        for registro in self.__almacen.leer():
            if registro.get("id_incidencia") == id_incidencia:
                return self.__a_incidencia(registro)
        return None


    def obtener_por_docente(self, id_docente):
        return [
            self.__a_incidencia(registro)
            for registro in self.__almacen.leer()
            if registro.get("id_docente") == id_docente
        ]


    def guardar(self, incidencia):
        if not isinstance(incidencia, Incidencia):
            raise TypeError("La incidencia debe ser un objeto Incidencia.")
        registros = self.__almacen.leer()
        if any(
            registro.get("id_incidencia") == incidencia.id_incidencia
            for registro in registros
        ):
            raise ValueError("Ya existe una incidencia con ese ID.")
        registros.append(self.__a_registro(incidencia))
        self.__almacen.guardar(registros)
        return incidencia


    def actualizar(self, incidencia):
        if not isinstance(incidencia, Incidencia):
            raise TypeError("La incidencia debe ser un objeto Incidencia.")
        registros = self.__almacen.leer()
        for indice, registro in enumerate(registros):
            if registro.get("id_incidencia") == incidencia.id_incidencia:
                registros[indice] = self.__a_registro(incidencia)
                self.__almacen.guardar(registros)
                return incidencia
        return None