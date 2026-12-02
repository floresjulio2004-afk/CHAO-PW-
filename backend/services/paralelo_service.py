from models.paralelo import Paralelo
from services.catalogo_service import CatalogoService, Campo


class ParaleloService(CatalogoService):
    clase = Paralelo
    campo_id = "id_paralelo"
    nombre_singular = "paralelo"
    nombre_plural = "paralelos"
    titulo = "Gestión de paralelos"
    campos = (
        Campo("nombre", "Letra del paralelo", ayuda="Ej: C"),
        Campo("descripcion", "Descripción", ayuda="Ej: Paralelo C"),
    )


    def __init__(self, repositorio, horario_repository, usuario_repository):
        super().__init__(repositorio, horario_repository)
        self._usuario_repository = usuario_repository


    def _generar_id(self, valores):
        return "PAR-" + self._slug(valores["nombre"])


    def _validar(self, registro):
        for otro in self._repositorio.obtener_todos():
            if (
                otro.id_paralelo != registro.id_paralelo
                and otro.nombre == registro.nombre
            ):
                raise ValueError("Ya existe un paralelo con esa letra.")


    def _motivo_en_uso(self, id_registro):
        horarios = self._contar_horarios(
            lambda horario: horario.id_paralelo == id_registro
        )
        if horarios:
            return (
                f"No se puede eliminar: {horarios} horario(s) usan este "
                "paralelo. Elimínalos primero."
            )
        estudiantes = sum(
            1 for usuario in self._usuario_repository.obtener_todos()
            if usuario.get("id_paralelo") == id_registro
        )
        if estudiantes:
            return (
                f"No se puede eliminar: {estudiantes} estudiante(s) pertenecen "
                "a este paralelo. Cámbialos de paralelo primero."
            )
        return None