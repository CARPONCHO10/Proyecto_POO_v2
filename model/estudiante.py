
class Estudiante:
    def __init__(self, cedula, nombre, edad, carrera, email):
        self.cedula = cedula
        self.nombre = nombre
        self.edad = edad
        self.carrera = carrera
        self.email = email

    def to_dict(self):
        return self.__dict__

    @staticmethod
    def from_dict(d):
        return Estudiante(**d)
