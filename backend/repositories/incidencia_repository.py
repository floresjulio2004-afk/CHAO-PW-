from abc import ABC, abstractmethod


class IncidenciaRepository(ABC):
    @abstractmethod
    def obtener_todos(self):
        pass


    @abstractmethod
    def obtener_por_id(self, id_incidencia):
        pass


    @abstractmethod
    def obtener_por_docente(self, id_docente):
        pass


    @abstractmethod
    def guardar(self, incidencia):
        pass


    @abstractmethod
    def actualizar(self, incidencia):
        pass