class CoordinadorFacade:

    def __init__(self, horarios, asignaturas, aulas, paralelos, periodos):
        self.__horarios = horarios
        self.__catalogos = {
            "asignaturas": asignaturas,
            "aulas": aulas,
            "paralelos": paralelos,
            "periodos": periodos
        }


    @property
    def horarios(self):
        return self.__horarios


    def catalogo(self, clave):
        """Servicio del catálogo pedido, o None si no existe."""
        return self.__catalogos.get(clave)


    def datos_formulario_horario(self):
        """Todo lo que necesita el formulario de horarios, en una llamada."""
        return {
            "asignaturas": self.__catalogos["asignaturas"].listar(),
            "paralelos": self.__catalogos["paralelos"].listar(),
            "periodos": self.__catalogos["periodos"].listar(),
            "aulas": self.__catalogos["aulas"].listar(),
            "docentes": self.__horarios.consultar_docentes()
        }