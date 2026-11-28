from abc import ABC, abstractmethod


class ReglaConflicto(ABC):
    @abstractmethod
    def revisar(self, horario, otro, nuevo, existente):
        pass


class ConflictoParalelo(ReglaConflicto):
    def revisar(self, horario, otro, nuevo, existente):
        if otro.id_paralelo == horario.id_paralelo:
            return "El paralelo ya tiene clase"
        return None


class ConflictoDocente(ReglaConflicto):
    def revisar(self, horario, otro, nuevo, existente):
        if otro.id_docente == horario.id_docente:
            return "El docente ya tiene clase"
        return None


class ConflictoAula(ReglaConflicto):
    def revisar(self, horario, otro, nuevo, existente):
        if existente.id_aula == nuevo.id_aula:
            return f"El aula {nuevo.id_aula} ya está ocupada"
        return None


def reglas_por_defecto():
    return [ConflictoParalelo(), ConflictoDocente(), ConflictoAula()]