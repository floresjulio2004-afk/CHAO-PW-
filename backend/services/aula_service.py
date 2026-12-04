from models.aula import Aula
from services.catalogo_service import CatalogoService, Campo


class AulaService(CatalogoService):
    clase = Aula
    campo_id = "id_aula"
    nombre_singular = "aula"
    nombre_plural = "aulas"
    titulo = "Gestión de aulas"
    campos = (
        Campo("id_aula", "Código del aula", solo_creacion=True, ayuda="Ej: 401"),
        Campo("nombre", "Nombre", ayuda="Ej: Laboratorio de Redes"),
        Campo("capacidad", "Capacidad", "number"),
        Campo("tipo", "Tipo", "select", ("aula", "laboratorio")),
    )


    def _generar_id(self, valores):
        return self._slug(valores["id_aula"])


    def _motivo_en_uso(self, id_registro):
        cantidad = self._contar_horarios(
            lambda horario: any(
                tiempo.id_aula == id_registro for tiempo in horario.tiempos
            )
        )
        if cantidad:
            return (
                f"No se puede eliminar: {cantidad} horario(s) usan esta "
                "aula. Elimínalos primero."
            )
        return None