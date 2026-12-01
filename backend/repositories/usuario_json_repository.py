from pathlib import Path
from threading import RLock

from models.usuario import Usuario
from repositories.almacen_json import AlmacenJson
from repositories.usuario_repository import UsuarioRepository


class UsuarioJsonRepository(UsuarioRepository):
    CAMPOS_PROTEGIDOS = {"id_usuario", "rol", "contrasena_hash"}
    VALIDADORES = {
        "nombre": Usuario.estructurar_nombre,
        "cedula": Usuario.validar_cedula,
        "correo": Usuario.estructurar_correo,
        "tema": Usuario.estructurar_tema,
    }

    def __init__(self, ruta_archivo=None, *, bloqueo=None):
        ruta_archivo = ruta_archivo or Path(__file__).resolve().parents[1] / "data" / "usuarios.json"
        self.__almacen = AlmacenJson(ruta_archivo, list)
        self.__bloqueo = bloqueo if bloqueo is not None else RLock()

    def obtener_todos(self):
        return self.__almacen.leer()

    def obtener_por_id(self, id_usuario):
        return next((u for u in self.obtener_todos() if u.get("id_usuario") == id_usuario), None)

    def obtener_por_correo(self, correo):
        if not isinstance(correo, str):
            return None
        correo = correo.strip().lower()
        return next((u for u in self.obtener_todos() if self.__valor(u, "correo") == correo), None)

    def guardar(self, usuario):
        if isinstance(usuario, Usuario):
            registro = {campo: getattr(usuario, campo) for campo in (
                "id_usuario", "nombre", "cedula", "correo", "contrasena_hash", "rol", "tema"
            )}
            registro.update(usuario.datos_adicionales())
        elif isinstance(usuario, dict):
            registro = usuario.copy()
        else:
            raise TypeError("El usuario debe ser un objeto Usuario o un diccionario.")

        for campo in self.CAMPOS_PROTEGIDOS:
            valor = registro.get(campo)
            if not isinstance(valor, str) or not valor.strip():
                raise ValueError(f"El campo {campo} no puede quedar vacío.")
            registro[campo] = valor.strip()

        registro.setdefault("tema", "claro")
        for campo, validar in self.VALIDADORES.items():
            registro[campo] = validar(registro.get(campo))

        with self.__bloqueo:
            usuarios = self.obtener_todos()
            self.__validar_unicos(usuarios, registro, ("correo", "cedula", "id_usuario"))
            usuarios.append(registro)
            self.__almacen.guardar(usuarios)
        return registro

    def actualizar(self, id_usuario, datos, *, contrasena_hash=None):
        if not isinstance(datos, dict):
            raise TypeError("Los datos deben ser un diccionario.")
        protegidos = self.CAMPOS_PROTEGIDOS.intersection(datos)
        if protegidos:
            raise ValueError("No se pueden modificar estos campos: " + ", ".join(sorted(protegidos)))

        with self.__bloqueo:
            usuarios = self.obtener_todos()
            for indice, usuario in enumerate(usuarios):
                if usuario.get("id_usuario") != id_usuario:
                    continue
                cambios = datos.copy()
                for campo, validar in self.VALIDADORES.items():
                    if campo in cambios and cambios[campo] != usuario.get(campo):
                        cambios[campo] = validar(cambios[campo])
                otros = (otro for posicion, otro in enumerate(usuarios) if posicion != indice)
                unicos = [campo for campo in ("correo", "cedula")
                          if campo in cambios and cambios[campo] != usuario.get(campo)]
                self.__validar_unicos(otros, cambios, unicos)
                if contrasena_hash is not None:
                    cambios["contrasena_hash"] = contrasena_hash
                actualizado = {**usuario, **cambios}
                usuarios[indice] = actualizado
                self.__almacen.guardar(usuarios)
                return actualizado
        return None

    def eliminar(self, id_usuario):
        with self.__bloqueo:
            usuarios = self.obtener_todos()
            restantes = [u for u in usuarios if u.get("id_usuario") != id_usuario]
            if len(restantes) == len(usuarios):
                return False
            self.__almacen.guardar(restantes)
        return True

    @staticmethod
    def __valor(usuario, campo):
        valor = usuario.get(campo)
        if isinstance(valor, str):
            return valor.strip().lower() if campo == "correo" else valor.strip()
        return None

    @classmethod
    def __validar_unicos(cls, usuarios, registro, campos):
        etiquetas = {"correo": "correo", "cedula": "número de cédula", "id_usuario": "ID"}
        for usuario in usuarios:
            for campo in campos:
                if cls.__valor(usuario, campo) == registro[campo]:
                    raise ValueError(f"Ya existe un usuario con ese {etiquetas[campo]}.")