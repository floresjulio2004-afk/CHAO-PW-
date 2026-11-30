class CoordinadorFacade:

    def __init__(self, horarios, asignaturas, aulas, paralelos, periodos, incidencias):
        self.__horarios = horarios
        self.__incidencias = incidencias
        self.__catalogos = {
            "asignaturas": asignaturas,
            "aulas": aulas,
            "paralelos": paralelos,
            "periodos": periodos
        }


    @property
    def horarios(self):
        return self.__horarios


    @property
    def incidencias(self):
        return self.__incidencias


    def catalogo(self, clave):
        return self.__catalogos.get(clave)


    def datos_formulario_horario(self):
        return {
            "asignaturas": self.__catalogos["asignaturas"].listar(),
            "paralelos": self.__catalogos["paralelos"].listar(),
            "periodos": self.__catalogos["periodos"].listar(),
            "aulas": self.__catalogos["aulas"].listar(),
            "docentes": self.__horarios.consultar_docentes()
        }