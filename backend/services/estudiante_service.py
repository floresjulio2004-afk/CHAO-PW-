from builders.constructor_horario import DIAS_SEMANA


ORDEN_DIAS = {dia: posicion for posicion, dia in enumerate(DIAS_SEMANA)}


class EstudianteService:
    def __init__(self, usuario_repository, horario_repository, asignatura_repository, aula_repository, horario_service):
        self.__usuario_repository = usuario_repository
        self.__horario_repository = horario_repository
        self.__asignatura_repository = asignatura_repository
        self.__aula_repository = aula_repository
        self.__horario_service = horario_service


    def consultar_horario(self, id_estudiante):
        self.__validar_id(id_estudiante)
        clases = self.__horario_service.clases_de_estudiante(id_estudiante)
        return self.__horario_service.armar_grilla(clases)


    def consultar_clase(self, id_estudiante, id_clase):
        self.__validar_id(id_estudiante)
        clases = self.__horario_service.clases_de_estudiante(id_estudiante)
        return next((clase for clase in clases if clase["id"] == id_clase), None)


    def consultar_asignaturas(self, id_estudiante):
        self.__validar_id(id_estudiante)
        asignaturas = {
            asignatura.id_asignatura: asignatura
            for asignatura in self.__asignatura_repository.obtener_todos()
        }
        docentes = self.__docentes()
        vistas = []
        for horario in self.__horarios_del_estudiante(id_estudiante):
            asignatura = asignaturas.get(horario.id_asignatura)
            docente = docentes.get(horario.id_docente)
            vistas.append({
                "codigo": asignatura.codigo if asignatura else horario.id_asignatura,
                "nombre": asignatura.nombre if asignatura else horario.id_asignatura,
                "creditos": asignatura.creditos if asignatura else "—",
                "docente": docente["nombre"] if docente else "Docente no registrado",
                "sesiones": [
                    f"{tiempo.dia} {tiempo.hora_inicio}–{tiempo.hora_fin} · Aula {tiempo.id_aula}"
                    for tiempo in self.__ordenar(horario.tiempos)
                ],
                "observacion": horario.observacion
            })
        return sorted(vistas, key=lambda vista: vista["nombre"].lower())


    def consultar_docentes(self, id_estudiante):
        self.__validar_id(id_estudiante)
        docentes = self.__docentes()
        nombres = self.__nombres_de_asignaturas()
        por_docente = {}
        for horario in self.__horarios_del_estudiante(id_estudiante):
            docente = docentes.get(horario.id_docente)
            if docente is None:
                continue
            vista = por_docente.setdefault(horario.id_docente, {
                "nombre": docente["nombre"],
                "correo": docente["correo"],
                "especialidad": docente.get("especialidad", "—"),
                "asignaturas": []
            })
            vista["asignaturas"].append(
                nombres.get(horario.id_asignatura, horario.id_asignatura)
            )
        return sorted(por_docente.values(), key=lambda vista: vista["nombre"].lower())


    def consultar_aulas(self, id_estudiante):
        self.__validar_id(id_estudiante)
        aulas = {
            aula.id_aula: aula
            for aula in self.__aula_repository.obtener_todos()
        }
        nombres = self.__nombres_de_asignaturas()
        por_aula = {}
        for horario in self.__horarios_del_estudiante(id_estudiante):
            materia = nombres.get(horario.id_asignatura, horario.id_asignatura)
            for tiempo in horario.tiempos:
                aula = aulas.get(tiempo.id_aula)
                vista = por_aula.setdefault(tiempo.id_aula, {
                    "id": tiempo.id_aula,
                    "nombre": aula.nombre if aula else "Aula sin registrar",
                    "capacidad": aula.capacidad if aula else "—",
                    "tipo": aula.tipo.capitalize() if aula else "—",
                    "usos": []
                })
                vista["usos"].append((tiempo, materia))
        resultado = []
        for vista in por_aula.values():
            usos = sorted(
                vista["usos"],
                key=lambda uso: (ORDEN_DIAS.get(uso[0].dia, 99), uso[0].hora_inicio)
            )
            vista["usos"] = [
                f"{tiempo.dia} {tiempo.hora_inicio}–{tiempo.hora_fin} · {materia}"
                for tiempo, materia in usos
            ]
            resultado.append(vista)
        return sorted(resultado, key=lambda vista: vista["id"])


    def __horarios_del_estudiante(self, id_estudiante):
        estudiante = self.__usuario_repository.obtener_por_id(id_estudiante)
        if (
            not estudiante
            or estudiante.get("rol") != "estudiante"
            or not estudiante.get("id_paralelo")
        ):
            return []
        return self.__horario_repository.obtener_por_paralelo(
            estudiante["id_paralelo"]
        )


    def __docentes(self):
        return {
            usuario["id_usuario"]: usuario
            for usuario in self.__usuario_repository.obtener_todos()
            if usuario.get("rol") == "docente"
        }


    def __nombres_de_asignaturas(self):
        return {
            asignatura.id_asignatura: asignatura.nombre
            for asignatura in self.__asignatura_repository.obtener_todos()
        }


    @staticmethod
    def __ordenar(tiempos):
        return sorted(
            tiempos,
            key=lambda tiempo: (ORDEN_DIAS.get(tiempo.dia, 99), tiempo.hora_inicio)
        )


    @staticmethod
    def __validar_id(id_estudiante):
        if id_estudiante is None or not str(id_estudiante).strip():
            raise ValueError("El ID del estudiante no puede quedar vacío.")