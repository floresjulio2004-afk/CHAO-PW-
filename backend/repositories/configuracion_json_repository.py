from pathlib import Path
from models.configuracion import Configuracion
from repositories.almacen_json import AlmacenJson
from repositories.configuracion_repository import ConfiguracionRepository


VALORES_POR_DEFECTO = {
    "nombre_institucion": "Universidad Laica Eloy Alfaro de Manabí",
    "hora_inicio_clases": "07:00",
    "hora_fin_clases": "21:00"
}


class ConfiguracionJsonRepository(ConfiguracionRepository):
    def __init__(self, ruta_archivo=None):
        if ruta_archivo is None:
            ruta_archivo = (
                Path(__file__).resolve().parent.parent
                / "data"
                / "configuracion.json"
            )
        self.__almacen = AlmacenJson(ruta_archivo, dict)


    def obtener(self):
        datos = {**VALORES_POR_DEFECTO, **self.__almacen.leer()}
        return Configuracion(
            datos["nombre_institucion"],
            datos["hora_inicio_clases"],
            datos["hora_fin_clases"]
        )


    def guardar(self, configuracion):
        if not isinstance(configuracion, Configuracion):
            raise TypeError("La configuración debe ser un objeto Configuracion.")
        self.__almacen.guardar({
            "nombre_institucion": configuracion.nombre_institucion,
            "hora_inicio_clases": configuracion.hora_inicio_clases,
            "hora_fin_clases": configuracion.hora_fin_clases
        })
        return configuracion