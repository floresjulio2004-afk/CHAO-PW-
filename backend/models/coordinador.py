from models.usuario import Usuario


class Coordinador(Usuario):
    def __init__(self, nombre, cedula, correo, contrasena_hash):
        super().__init__(None, nombre, cedula, correo, contrasena_hash, "coordinador")


    def datos_adicionales(self):
        return {}