from dataclasses import asdict, dataclass
from pathlib import Path

from repositories.almacen_json import AlmacenJson


@dataclass(frozen=True)
class ConfiguracionSistema:
    nombre_institucion: str = "C.H.A.O."
    descripcion: str = "Sistema de Control de Horarios Académicos Organizados"
    hora_inicio_clases: str = "00:00"
    hora_fin_clases: str = "23:59"


class ConfiguracionJsonRepository:
    def __init__(self, ruta_archivo=None):
        if ruta_archivo is None:
            ruta_archivo = Path(__file__).resolve().parents[1] / "data" / "configuracion.json"
        self.__almacen = AlmacenJson(ruta_archivo, dict)

    def obtener(self):
        datos = self.__almacen.leer()
        campos = asdict(ConfiguracionSistema())
        return ConfiguracionSistema(**{campo: datos.get(campo, valor) for campo, valor in campos.items()})

    def guardar(self, configuracion):
        self.__almacen.guardar(asdict(configuracion))