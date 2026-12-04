from datetime import datetime


class Configuracion:
    def __init__(self, nombre_institucion, hora_inicio_clases, hora_fin_clases):
        self.nombre_institucion = nombre_institucion
        self.hora_inicio_clases = hora_inicio_clases
        self.hora_fin_clases = hora_fin_clases
        if self.hora_inicio_clases >= self.hora_fin_clases:
            raise ValueError("La hora de inicio de clases debe ser anterior a la hora de fin.")


    @property
    def nombre_institucion(self):
        return self.__nombre_institucion


    @nombre_institucion.setter
    def nombre_institucion(self, nombre):
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("El nombre de la institución no puede quedar vacío.")
        nombre = nombre.strip()
        if len(nombre) > 80:
            raise ValueError("El nombre de la institución no puede superar los 80 caracteres.")
        self.__nombre_institucion = nombre


    @property
    def hora_inicio_clases(self):
        return self.__hora_inicio_clases


    @hora_inicio_clases.setter
    def hora_inicio_clases(self, hora):
        self.__hora_inicio_clases = self.__validar_hora(hora)


    @property
    def hora_fin_clases(self):
        return self.__hora_fin_clases


    @hora_fin_clases.setter
    def hora_fin_clases(self, hora):
        self.__hora_fin_clases = self.__validar_hora(hora)


    @staticmethod
    def __validar_hora(hora):
        if not isinstance(hora, str):
            raise ValueError("La hora debe tener el formato HH:MM.")
        try:
            return datetime.strptime(hora.strip(), "%H:%M").strftime("%H:%M")
        except ValueError:
            raise ValueError("La hora debe tener el formato HH:MM.")