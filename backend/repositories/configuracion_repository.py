from abc import ABC, abstractmethod


class ConfiguracionRepository(ABC):
    @abstractmethod
    def obtener(self):
        pass


    @abstractmethod
    def guardar(self, configuracion):
        pass