
from utils.constants import NOTA_MINIMA_APROBACION

class Matricula:
    def __init__(self, estudiante, asignatura, nota):
        self.estudiante = estudiante
        self.asignatura = asignatura
        self.nota = nota

    def estado(self):
        return "Aprobado" if self.nota >= NOTA_MINIMA_APROBACION else "Reprobado"

    def to_dict(self):
        return {"cedula": self.estudiante.cedula,
                "codigo": self.asignatura.codigo,
                "nota": self.nota}
