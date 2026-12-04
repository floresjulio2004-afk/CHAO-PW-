from models.periodo_academico import PeriodoAcademico
from services.catalogo_service import CatalogoService, Campo


class PeriodoService(CatalogoService):
    clase = PeriodoAcademico
    campo_id = "id_periodo"
    nombre_singular = "período"
    nombre_plural = "períodos"
    titulo = "Gestión de períodos académicos"
    campos = (
        Campo("nombre", "Nombre", ayuda="Ej: 2027-1"),
        Campo("fecha_inicio", "Fecha de inicio", "date"),
        Campo("fecha_fin", "Fecha de fin", "date"),
        Campo("estado", "Estado", "select", ("activo", "inactivo")),
    )


    def _generar_id(self, valores):
        return "PER-" + self._slug(valores["nombre"])


    def _validar(self, registro):
        for otro in self._repositorio.obtener_todos():
            if otro.id_periodo == registro.id_periodo:
                continue
            if otro.nombre.lower() == registro.nombre.lower():
                raise ValueError("Ya existe un período con ese nombre.")
            if registro.estado == "activo" and otro.estado == "activo":
                raise ValueError(
                    f"Ya hay un período activo ({otro.nombre}). "
                    "Desactívalo primero."
                )


    def _motivo_en_uso(self, id_registro):
        cantidad = self._contar_horarios(
            lambda horario: horario.id_periodo == id_registro
        )
        if cantidad:
            return (
                f"No se puede eliminar: {cantidad} horario(s) usan este "
                "período. Elimínalos primero."
            )
        return None