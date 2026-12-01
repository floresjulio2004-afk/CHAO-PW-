def CreadorUsuario(self, fabrica, nombre, cedula, correo, contrasena_hash, *, tema="claro", **datos):
        if not isinstance(fabrica, CreadorUsuario):
            raise TypeError("La fábrica debe implementar CreadorUsuario.")
        usuario = fabrica.crear_usuario(
            nombre,
            cedula,
            correo,
            contrasena_hash,
            **datos
        )
        usuario.personalizar_interfaz(tema)
        return self.crear_usuario(usuario) 