from abc import ABC, abstractmethod


class EstadoIncidencia(ABC):
    
    nombre = ""
    etiqueta = ""
    accion = None  


    @abstractmethod
    def siguiente(self):
        pass


class Pendiente(EstadoIncidencia):
    nombre = "pendiente"
    etiqueta = "Pendiente"
    accion = "Marcar en revisión"


    def siguiente(self):
        return EnRevision()


class EnRevision(EstadoIncidencia):
    nombre = "en_revision"
    etiqueta = "En revisión"
    accion = "Marcar como resuelta"


    def siguiente(self):
        return Resuelta()


class Resuelta(EstadoIncidencia):
    nombre = "resuelta"
    etiqueta = "Resuelta"
    accion = None


    def siguiente(self):
        raise ValueError("La incidencia ya está resuelta.")


ESTADOS = {
    estado.nombre: estado
    for estado in (Pendiente(), EnRevision(), Resuelta())
}


def estado_desde_nombre(nombre):
    if not isinstance(nombre, str) or nombre.strip().lower() not in ESTADOS:
        raise ValueError("El estado de la incidencia no es válido.")
    return ESTADOS[nombre.strip().lower()]