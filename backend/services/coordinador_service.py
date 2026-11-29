from collections import Counter


class CoordinadorService:
    def __init__(self, horario_repository, aula_repository, asignatura_repository, usuario_repository, paralelo_repository, periodo_repository, configuracion_repository, horario_service, fabrica_constructor):
        self.__horario_repository = horario_repository
        self.__aula_repository = aula_repository
        self.__asignatura_repository = asignatura_repository
        self.__usuario_repository = usuario_repository
        self.__paralelo_repository = paralelo_repository
        self.__periodo_repository = periodo_repository
        self.__configuracion_repository = configuracion_repository
        self.__horario_service = horario_service
        self.__fabrica_constructor = fabrica_constructor

    def crear_horario(self, horario):
        self.__validar(horario)
        return self.__horario_repository.guardar(horario)


    def modificar_horario(self, id_horario, datos):
        existente = self.__horario_repository.obtener_por_id(id_horario)
        if existente is None:
            raise ValueError("No se encontró el horario.")
        horario = self.__construir(datos, id_horario, existente.estado)
        self.__validar(horario)
        return self.__horario_repository.actualizar(horario)


    def consultar_horario(self, id_horario):
        """Un horario como diccionario, listo para llenar el formulario."""
        horario = self.__horario_repository.obtener_por_id(id_horario)
        if horario is None:
            return None
        return {
            "id_horario": horario.id_horario,
            "id_asignatura": horario.id_asignatura,
            "id_paralelo": horario.id_paralelo,
            "id_periodo": horario.id_periodo,
            "id_docente": horario.id_docente,
            "observacion": horario.observacion,
            "tiempos": [
                {
                    "dia": tiempo.dia,
                    "hora_inicio": tiempo.hora_inicio,
                    "hora_fin": tiempo.hora_fin,
                    "id_aula": tiempo.id_aula
                }
                for tiempo in horario.tiempos
            ]
        }


    def consultar_horarios(self):
        asignaturas = {
            asignatura.id_asignatura: asignatura.nombre
            for asignatura in self.__asignatura_repository.obtener_todos()
        }
        paralelos = {
            paralelo.id_paralelo: f"Paralelo {paralelo.nombre}"
            for paralelo in self.__paralelo_repository.obtener_todos()
        }
        periodos = {
            periodo.id_periodo: periodo.nombre
            for periodo in self.__periodo_repository.obtener_todos()
        }
        usuarios = self.__usuario_repository.obtener_todos()
        docentes = {
            usuario["id_usuario"]: usuario["nombre"]
            for usuario in usuarios
            if usuario.get("rol") == "docente"
        }
        estudiantes_por_paralelo = Counter(
            usuario.get("id_paralelo")
            for usuario in usuarios
            if usuario.get("rol") == "estudiante"
        )
        vistas = []
        for horario in self.__horario_repository.obtener_todos():
            vistas.append({
                "id_horario": horario.id_horario,
                "asignatura": asignaturas.get(horario.id_asignatura, horario.id_asignatura),
                "paralelo": paralelos.get(horario.id_paralelo, horario.id_paralelo),
                "periodo": periodos.get(horario.id_periodo, horario.id_periodo),
                "docente": docentes.get(horario.id_docente, "Docente no registrado"),
                "sesiones": [
                    {
                        "dia": tiempo.dia,
                        "hora_inicio": tiempo.hora_inicio,
                        "hora_fin": tiempo.hora_fin,
                        "id_aula": tiempo.id_aula
                    }
                    for tiempo in horario.tiempos
                ],
                "estudiantes": estudiantes_por_paralelo.get(horario.id_paralelo, 0),
                "observacion": horario.observacion
            })
        return sorted(
            vistas,
            key=lambda vista: (vista["asignatura"].lower(), vista["paralelo"])
        )


    def eliminar_horario(self, id_horario):
        return self.__horario_repository.eliminar(id_horario)


    def generar_horario(self, datos):
        return self.crear_horario(self.__construir(datos))

    def consultar_docentes(self):
        docentes = [
            {
                "id_usuario": usuario["id_usuario"],
                "nombre": usuario["nombre"],
                "cedula": usuario["cedula"]
            }
            for usuario in self.__usuario_repository.obtener_todos()
            if usuario.get("rol") == "docente"
        ]
        return sorted(docentes, key=lambda docente: docente["nombre"].lower())

    def __construir(self, datos, id_horario=None, estado="activo"):
        constructor = (
            self.__fabrica_constructor()
            .con_id(id_horario)
            .con_asignatura(datos.get("id_asignatura"))
            .con_paralelo(datos.get("id_paralelo"))
            .con_periodo(datos.get("id_periodo"))
            .con_docente(datos.get("id_docente"))
            .con_estado(estado)
            .con_observacion(datos.get("observacion"))
        )
        for tiempo in datos.get("tiempos", []):
            constructor.agregar_tiempo(
                tiempo.get("dia"),
                tiempo.get("hora_inicio"),
                tiempo.get("hora_fin"),
                tiempo.get("id_aula")
            )
        return constructor.construir()


    def __validar(self, horario):
        """Las mismas reglas al crear y al modificar, en este orden."""
        self.__validar_referencias(horario)
        self.__validar_periodo_activo(horario)
        self.__validar_jornada(horario)
        self.__horario_service.validar_conflictos(horario)
        self.__validar_duplicado(horario)


    def __validar_referencias(self, horario):
        if self.__asignatura_repository.obtener_por_id(horario.id_asignatura) is None:
            raise ValueError("La asignatura seleccionada no existe.")
        if self.__paralelo_repository.obtener_por_id(horario.id_paralelo) is None:
            raise ValueError("El paralelo seleccionado no existe.")
        if self.__periodo_repository.obtener_por_id(horario.id_periodo) is None:
            raise ValueError("El periodo académico seleccionado no existe.")
        docente = self.__usuario_repository.obtener_por_id(horario.id_docente)
        if not docente or docente.get("rol") != "docente":
            raise ValueError("El docente seleccionado no es válido.")
        for tiempo in horario.tiempos:
            if self.__aula_repository.obtener_por_id(tiempo.id_aula) is None:
                raise ValueError(f"El aula {tiempo.id_aula} no existe.")


    def __validar_periodo_activo(self, horario):
        periodo = self.__periodo_repository.obtener_por_id(horario.id_periodo)
        if periodo.estado != "activo":
            raise ValueError(
                f"El periodo {periodo.nombre} no está activo. "
                "Solo se pueden crear o modificar horarios en un periodo activo."
            )


    def __validar_jornada(self, horario):
        configuracion = self.__configuracion_repository.obtener()
        inicio = configuracion.hora_inicio_clases
        fin = configuracion.hora_fin_clases
        for tiempo in horario.tiempos:
            if tiempo.hora_inicio < inicio or tiempo.hora_fin > fin:
                raise ValueError(
                    f"Las clases deben estar entre las {inicio} y las {fin}."
                )


    def __validar_duplicado(self, horario):
        for otro in self.__horario_repository.obtener_por_paralelo(horario.id_paralelo):
            if (
                otro.id_asignatura == horario.id_asignatura
                and otro.id_periodo == horario.id_periodo
                and otro.id_horario != horario.id_horario
            ):
                raise ValueError(
                    "Esa asignatura ya tiene un horario para ese paralelo "
                    "en el periodo elegido."
                )