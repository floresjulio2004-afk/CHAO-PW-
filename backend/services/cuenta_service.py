LONGITUD_MINIMA_CONTRASENA = 8


class CuentaService:
    def __init__(self, usuario_repository, gestor_contrasenas):
        self.__usuario_repository = usuario_repository
        self.__gestor_contrasenas = gestor_contrasenas


    def cambiar_contrasena(self, id_usuario, actual, nueva, confirmacion):
        usuario = self.__usuario_repository.obtener_por_id(id_usuario)
        if usuario is None:
            raise ValueError("No se encontró el usuario.")
        if not self.__gestor_contrasenas.verificar_contrasena(
            actual,
            usuario.get("contrasena_hash", "")
        ):
            raise ValueError("La contraseña actual no es correcta.")
        if nueva != confirmacion:
            raise ValueError("La confirmación no coincide con la nueva contraseña.")
        self.__validar_longitud(nueva)
        if nueva == actual:
            raise ValueError("La nueva contraseña debe ser distinta de la actual.")
        self.__guardar(id_usuario, nueva)


    def restablecer_contrasena(self, id_usuario, nueva):
        if self.__usuario_repository.obtener_por_id(id_usuario) is None:
            raise ValueError("No se encontró el usuario.")
        self.__validar_longitud(nueva)
        self.__guardar(id_usuario, nueva)


    @staticmethod
    def __validar_longitud(contrasena):
        if not isinstance(contrasena, str) or len(contrasena) < LONGITUD_MINIMA_CONTRASENA:
            raise ValueError(f"La contraseña debe tener al menos {LONGITUD_MINIMA_CONTRASENA} caracteres.")


    def __guardar(self, id_usuario, contrasena):
        contrasena_hash = self.__gestor_contrasenas.generar_hash(contrasena)
        self.__usuario_repository.actualizar_contrasena(id_usuario, contrasena_hash)