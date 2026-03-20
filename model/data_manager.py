import sqlite3
import os
from utils.constants import ARCHIVO_DATOS
from model.estudiante import Estudiante
from model.asignatura import Asignatura
from model.matricula import Matricula


class DataManager:
    """Gestiona la persistencia con SQLite. 
    La interfaz pública es idéntica a la versión JSON:
    listas estudiantes / asignaturas / matriculas y set carreras."""

    def __init__(self):
        self.estudiantes: list[Estudiante] = []
        self.asignaturas: list[Asignatura] = []
        self.matriculas:  list[Matricula]  = []
        self.carreras:    set[str]         = set()

        os.makedirs("data", exist_ok=True)
        self._con = sqlite3.connect(ARCHIVO_DATOS)
        self._con.row_factory = sqlite3.Row  
        self._crear_tablas()

  

    def _crear_tablas(self):
        """Crea las tablas solo si no existen (seguro ejecutar siempre)."""
        with self._con:
            self._con.executescript("""
                CREATE TABLE IF NOT EXISTS estudiantes (
                    cedula  TEXT PRIMARY KEY,
                    nombre  TEXT NOT NULL,
                    edad    INTEGER NOT NULL,
                    carrera TEXT NOT NULL,
                    email   TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS asignaturas (
                    codigo   TEXT PRIMARY KEY,
                    nombre   TEXT NOT NULL,
                    docente  TEXT NOT NULL,
                    creditos INTEGER NOT NULL
                );

                CREATE TABLE IF NOT EXISTS matriculas (
                    cedula TEXT NOT NULL REFERENCES estudiantes(cedula),
                    codigo TEXT NOT NULL REFERENCES asignaturas(codigo),
                    nota   REAL NOT NULL,
                    PRIMARY KEY (cedula, codigo)
                );
            """)



    def guardar(self):
        """Sincroniza las listas en memoria con la base de datos."""
        with self._con:
            self._con.execute("DELETE FROM estudiantes")
            self._con.executemany(
                "INSERT INTO estudiantes VALUES (?,?,?,?,?)",
                [(e.cedula, e.nombre, e.edad, e.carrera, e.email)
                 for e in self.estudiantes]
            )

            self._con.execute("DELETE FROM asignaturas")
            self._con.executemany(
                "INSERT INTO asignaturas VALUES (?,?,?,?)",
                [(a.codigo, a.nombre, a.docente, a.creditos)
                 for a in self.asignaturas]
            )

            self._con.execute("DELETE FROM matriculas")
            self._con.executemany(
                "INSERT INTO matriculas VALUES (?,?,?)",
                [(m.estudiante.cedula, m.asignatura.codigo, m.nota)
                 for m in self.matriculas]
            )

  

    def cargar(self):
        """Carga toda la BD en las listas en memoria."""
        cur = self._con.cursor()

        dic_est: dict[str, Estudiante] = {}
        for row in cur.execute("SELECT * FROM estudiantes"):
            e = Estudiante(row["cedula"], row["nombre"],
                           row["edad"],   row["carrera"], row["email"])
            self.estudiantes.append(e)
            dic_est[e.cedula] = e
            self.carreras.add(e.carrera)

        dic_asig: dict[str, Asignatura] = {}
        for row in cur.execute("SELECT * FROM asignaturas"):
            a = Asignatura(row["codigo"], row["nombre"],
                           row["docente"], row["creditos"])
            self.asignaturas.append(a)
            dic_asig[a.codigo] = a

        for row in cur.execute("SELECT * FROM matriculas"):
            e = dic_est.get(row["cedula"])
            a = dic_asig.get(row["codigo"])
            if e and a:
                self.matriculas.append(Matricula(e, a, row["nota"]))