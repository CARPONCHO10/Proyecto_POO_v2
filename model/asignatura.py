
class Asignatura:
    def __init__(self, codigo, nombre, docente, creditos):
        self.codigo = codigo
        self.nombre = nombre
        self.docente = docente
        self.creditos = creditos

    def to_dict(self):
        return self.__dict__

    @staticmethod
    def from_dict(d):
        return Asignatura(**d)
