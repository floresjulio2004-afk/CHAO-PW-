from models.asignatura import Asignatura
from services.catalogo_service import CatalogoService, Campo


class AsignaturaService(CatalogoService):
    clase = Asignatura
    campo_id = "id_asignatura"
    nombre_singular = "asignatura"
    nombre_plural = "asignaturas"
    titulo = "Gestión de asignaturas"
    campos = (
        Campo("codigo", "Código", ayuda="Ej: POO"),
        Campo("nombre", "Nombre", ayuda="Ej: Programación Orientada a Objetos"),
        Campo("creditos", "Créditos", "number"),
    )


    def _generar_id(self, valores):
        return "ASG-" + self._slug(valores["codigo"])


    def _validar(self, registro):
        for otra in self._repositorio.obtener_todos():
            if (
                otra.id_asignatura != registro.id_asignatura
                and otra.codigo.lower() == registro.codigo.lower()
            ):
                raise ValueError("Ya existe una asignatura con ese código.")


    def _motivo_en_uso(self, id_registro):
        cantidad = self._contar_horarios(
            lambda horario: horario.id_asignatura == id_registro
        )
        if cantidad:
            return (
                f"No se puede eliminar: {cantidad} horario(s) usan esta "
                "asignatura. Elimínalos primero."
            )
        return None