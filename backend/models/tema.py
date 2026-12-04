from abc import ABC, abstractmethod


class Tema(ABC):
    nombre = ""
    etiqueta = ""


    @abstractmethod
    def clase_css(self):
        pass


class TemaClaro(Tema):
    nombre = "claro"
    etiqueta = "Claro"


    def clase_css(self):
        return "tema-claro"


class TemaOscuro(Tema):
    nombre = "oscuro"
    etiqueta = "Oscuro"


    def clase_css(self):
        return "tema-oscuro"


class CatalogoTemas:
    def __init__(self, temas):
        if not temas or not all(isinstance(tema, Tema) for tema in temas):
            raise TypeError("Los temas deben ser objetos Tema.")
        self.__temas = {tema.nombre: tema for tema in temas}
        self.__orden = [tema.nombre for tema in temas]


    def obtener(self, nombre):
        if not isinstance(nombre, str) or nombre.strip().lower() not in self.__temas:
            raise ValueError("El tema elegido no existe.")
        return self.__temas[nombre.strip().lower()]


    def obtener_o_defecto(self, nombre):
        try:
            return self.obtener(nombre)
        except ValueError:
            return self.__temas[self.__orden[0]]


    def siguiente(self, nombre):
        actual = self.obtener_o_defecto(nombre).nombre
        posicion = self.__orden.index(actual)
        return self.__temas[self.__orden[(posicion + 1) % len(self.__orden)]]


    @classmethod
    def por_defecto(cls):
        return cls([TemaClaro(), TemaOscuro()])