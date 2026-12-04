class TemaService:
    def __init__(self, usuario_repository, catalogo_temas):
        self.__usuario_repository = usuario_repository
        self.__catalogo_temas = catalogo_temas


    def consultar_tema(self, id_usuario):
        usuario = self.__usuario_repository.obtener_por_id(id_usuario)
        nombre = usuario.get("tema") if usuario else None
        return self.__catalogo_temas.obtener_o_defecto(nombre).nombre


    def cambiar_tema(self, id_usuario, nombre):
        tema = self.__catalogo_temas.obtener(nombre)
        actualizado = self.__usuario_repository.actualizar(
            id_usuario,
            {"tema": tema.nombre}
        )
        if actualizado is None:
            raise ValueError("No se encontró el usuario.")
        return tema.nombre