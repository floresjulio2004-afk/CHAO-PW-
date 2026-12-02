import re
from abc import ABC, abstractmethod
from typing import NamedTuple


class Campo(NamedTuple):
    nombre: str
    etiqueta: str
    tipo: str = "text"
    opciones: tuple = ()
    solo_creacion: bool = False
    ayuda: str = ""


class CatalogoService(ABC):
    clase = None
    campo_id = ""
    nombre_singular = ""
    nombre_plural = ""
    titulo = ""
    campos = ()


    def __init__(self, repositorio, horario_repository):
        self._repositorio = repositorio
        self._horario_repository = horario_repository


    def listar(self):
        return [
            self.__a_diccionario(registro)
            for registro in self._repositorio.obtener_todos()
        ]


    def obtener(self, id_registro):
        registro = self._repositorio.obtener_por_id(id_registro)
        return self.__a_diccionario(registro) if registro else None


    def crear(self, datos):
        valores = self.__leer_valores(datos, es_creacion=True)
        identificador = self._generar_id(valores)
        registro = self.clase(**{**valores, self.campo_id: identificador})
        identificador = getattr(registro, self.campo_id)
        if self._repositorio.obtener_por_id(identificador) is not None:
            raise ValueError(f"Ya existe un registro con ese código en {self.nombre_plural}.")
        self._validar(registro)
        return self._repositorio.guardar(registro)


    def modificar(self, id_registro, datos):
        if self._repositorio.obtener_por_id(id_registro) is None:
            raise ValueError("No se encontró el registro.")
        valores = self.__leer_valores(datos, es_creacion=False)
        registro = self.clase(**{**valores, self.campo_id: id_registro})
        self._validar(registro)
        return self._repositorio.actualizar(id_registro, registro)


    def eliminar(self, id_registro):
        if self._repositorio.obtener_por_id(id_registro) is None:
            return False
        motivo = self._motivo_en_uso(id_registro)
        if motivo:
            raise ValueError(motivo)
        return self._repositorio.eliminar(id_registro)


    @abstractmethod
    def _generar_id(self, valores):
        pass


    @abstractmethod
    def _motivo_en_uso(self, id_registro):
        pass


    def _validar(self, registro):
        pass


    def _contar_horarios(self, condicion):
        return sum(
            1 for horario in self._horario_repository.obtener_todos()
            if condicion(horario)
        )


    @staticmethod
    def _slug(texto):
        return re.sub(r"[^A-Z0-9]+", "-", str(texto).upper()).strip("-")


    def __leer_valores(self, datos, es_creacion):
        valores = {}
        for campo in self.campos:
            if campo.solo_creacion and not es_creacion:
                continue
            texto = str(datos.get(campo.nombre, "")).strip()
            if campo.tipo == "number":
                if not (texto.isascii() and texto.isdigit()):
                    raise ValueError(f"{campo.etiqueta} debe ser un número entero positivo.")
                valores[campo.nombre] = int(texto)
            elif campo.tipo == "select":
                if texto not in campo.opciones:
                    raise ValueError(f"Elige una opción válida en {campo.etiqueta.lower()}.")
                valores[campo.nombre] = texto
            else:
                valores[campo.nombre] = texto
        return valores


    def __a_diccionario(self, registro):
        datos = {
            campo.nombre: getattr(registro, campo.nombre)
            for campo in self.campos
        }
        datos["id"] = getattr(registro, self.campo_id)
        return datos