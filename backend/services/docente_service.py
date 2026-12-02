import zlib
from builders.constructor_horario import DIAS_SEMANA


ORDEN_DIAS = {dia: posicion for posicion, dia in enumerate(DIAS_SEMANA)}


class DocenteService:
    def __init__(self, horario_repository, asignatura_repository, aula_repository, paralelo_repository, periodo_repository, configuracion_repository, horario_service, incidencia_service):
        self.__horario_repository = horario_repository
        self.__asignatura_repository = asignatura_repository
        self.__aula_repository = aula_repository
        self.__paralelo_repository = paralelo_repository
        self.__periodo_repository = periodo_repository
        self.__configuracion_repository = configuracion_repository
        self.__horario_service = horario_service
        self.__incidencia_service = incidencia_service


    def consultar_horario(self, id_docente):
        self.__validar_id(id_docente)
        asignaturas = self.__nombres_de_asignaturas()
        paralelos = self.__nombres_de_paralelos()
        aulas = {
            aula.id_aula: aula.nombre
            for aula in self.__aula_repository.obtener_todos()
        }
        clases = []
        for horario in self.__horarios_activos(id_docente):
            color = zlib.crc32(horario.id_horario.encode("utf-8")) % 5
            for tiempo in horario.tiempos:
                clases.append({
                    "dia": tiempo.dia,
                    "hora_inicio": tiempo.hora_inicio,
                    "hora_fin": tiempo.hora_fin,
                    "asignatura": asignaturas.get(horario.id_asignatura, horario.id_asignatura),
                    "paralelo": paralelos.get(horario.id_paralelo, horario.id_paralelo),
                    "salon": aulas.get(tiempo.id_aula, "Aula sin registrar"),
                    "codigo_aula": tiempo.id_aula,
                    "color": color
                })
        return self.__horario_service.armar_grilla(clases)


    def consultar_asignaturas(self, id_docente):
        self.__validar_id(id_docente)
        asignaturas = {
            asignatura.id_asignatura: asignatura
            for asignatura in self.__asignatura_repository.obtener_todos()
        }
        paralelos = self.__nombres_de_paralelos()
        vistas = []
        for horario in self.__horarios_activos(id_docente):
            asignatura = asignaturas.get(horario.id_asignatura)
            vistas.append({
                "codigo": asignatura.codigo if asignatura else horario.id_asignatura,
                "nombre": asignatura.nombre if asignatura else horario.id_asignatura,
                "creditos": asignatura.creditos if asignatura else "—",
                "paralelo": paralelos.get(horario.id_paralelo, horario.id_paralelo),
                "sesiones": [
                    f"{tiempo.dia} {tiempo.hora_inicio}–{tiempo.hora_fin} · Aula {tiempo.id_aula}"
                    for tiempo in self.__ordenar(horario.tiempos)
                ]
            })
        return sorted(vistas, key=lambda vista: (vista["nombre"].lower(), vista["paralelo"]))


    def consultar_aulas(self, id_docente):
        self.__validar_id(id_docente)
        aulas = {
            aula.id_aula: aula
            for aula in self.__aula_repository.obtener_todos()
        }
        nombres = self.__nombres_de_asignaturas()
        paralelos = self.__nombres_de_paralelos()
        por_aula = {}
        for horario in self.__horarios_activos(id_docente):
            materia = nombres.get(horario.id_asignatura, horario.id_asignatura)
            paralelo = paralelos.get(horario.id_paralelo, horario.id_paralelo)
            for tiempo in horario.tiempos:
                aula = aulas.get(tiempo.id_aula)
                vista = por_aula.setdefault(tiempo.id_aula, {
                    "id": tiempo.id_aula,
                    "nombre": aula.nombre if aula else "Aula sin registrar",
                    "capacidad": aula.capacidad if aula else "—",
                    "tipo": aula.tipo.capitalize() if aula else "—",
                    "usos": []
                })
                vista["usos"].append((tiempo, f"{materia} ({paralelo})"))
        resultado = []
        for vista in por_aula.values():
            usos = sorted(
                vista["usos"],
                key=lambda uso: (ORDEN_DIAS.get(uso[0].dia, 99), uso[0].hora_inicio)
            )
            vista["usos"] = [
                f"{tiempo.dia} {tiempo.hora_inicio}–{tiempo.hora_fin} · {detalle}"
                for tiempo, detalle in usos
            ]
            resultado.append(vista)
        return sorted(resultado, key=lambda vista: vista["id"])


    def consultar_disponibilidad(self, id_docente):
        self.__validar_id(id_docente)
        configuracion = self.__configuracion_repository.obtener()
        inicio = configuracion.hora_inicio_clases
        fin = configuracion.hora_fin_clases
        nombres = self.__nombres_de_asignaturas()
        sesiones_por_dia = {dia: [] for dia in DIAS_SEMANA}
        for horario in self.__horarios_activos(id_docente):
            materia = nombres.get(horario.id_asignatura, horario.id_asignatura)
            for tiempo in horario.tiempos:
                if tiempo.dia in sesiones_por_dia:
                    sesiones_por_dia[tiempo.dia].append((tiempo, materia))
        dias = []
        for dia in DIAS_SEMANA:
            sesiones = sorted(
                sesiones_por_dia[dia],
                key=lambda sesion: sesion[0].hora_inicio
            )
            libres = []
            cursor = inicio
            for tiempo, _ in sesiones:
                if tiempo.hora_inicio >= fin:
                    break
                if tiempo.hora_inicio > cursor:
                    libres.append(f"{cursor}–{tiempo.hora_inicio}")
                cursor = max(cursor, tiempo.hora_fin)
            if cursor < fin:
                libres.append(f"{cursor}–{fin}")
            dias.append({
                "dia": dia,
                "libres": libres,
                "ocupadas": [
                    f"{tiempo.hora_inicio}–{tiempo.hora_fin} · {materia}"
                    for tiempo, materia in sesiones
                ]
            })
        return {"inicio": inicio, "fin": fin, "dias": dias}


    def tipos_incidencia(self):
        return self.__incidencia_service.tipos()


    def reportar_incidencia(self, id_docente, descripcion, tipo):
        self.__validar_id(id_docente)
        return self.__incidencia_service.reportar(id_docente, descripcion, tipo)


    def consultar_incidencias(self, id_docente):
        self.__validar_id(id_docente)
        return self.__incidencia_service.consultar_de_docente(id_docente)


    def __horarios_activos(self, id_docente):
        activos = {
            periodo.id_periodo
            for periodo in self.__periodo_repository.obtener_todos()
            if periodo.estado == "activo"
        }
        return [
            horario
            for horario in self.__horario_repository.obtener_por_docente(id_docente)
            if horario.id_periodo in activos
        ]


    def __nombres_de_asignaturas(self):
        return {
            asignatura.id_asignatura: asignatura.nombre
            for asignatura in self.__asignatura_repository.obtener_todos()
        }


    def __nombres_de_paralelos(self):
        return {
            paralelo.id_paralelo: f"Paralelo {paralelo.nombre}"
            for paralelo in self.__paralelo_repository.obtener_todos()
        }


    @staticmethod
    def __ordenar(tiempos):
        return sorted(
            tiempos,
            key=lambda tiempo: (ORDEN_DIAS.get(tiempo.dia, 99), tiempo.hora_inicio)
        )


    @staticmethod
    def __validar_id(id_docente):
        if id_docente is None or not str(id_docente).strip():
            raise ValueError("El ID del docente no puede quedar vacío.")