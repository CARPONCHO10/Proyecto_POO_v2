from model.estudiante import Estudiante
from model.asignatura import Asignatura
from model.matricula import Matricula
from utils.constants import NOTA_MINIMA_APROBACION, PERIODO


class Controller:
    """Capa de lógica de negocio: actúa entre la Vista y el Modelo."""

    def __init__(self, data):
        self.data = data  # DataManager

    # ──────────────────────────────────────────────────────────────
    # Estudiantes
    # ──────────────────────────────────────────────────────────────

    def registrar_estudiante(self, cedula, nombre, edad, carrera, email) -> tuple:
        if cedula in self._dic_estudiantes():
            return False, "Ya existe un estudiante con esa cédula."
        e = Estudiante(cedula, nombre, edad, carrera, email)
        self.data.estudiantes.append(e)
        self.data.carreras.add(carrera)
        self.data.guardar()
        return True, f"Estudiante '{nombre}' registrado correctamente."

    def editar_estudiante(self, cedula, nombre, edad, carrera, email) -> tuple:
        e = self._dic_estudiantes().get(cedula)
        if not e:
            return False, "Estudiante no encontrado."
        e.nombre = nombre
        e.edad = edad
        e.carrera = carrera
        e.email = email
        self.data.carreras.add(carrera)
        self.data.guardar()
        return True, "Estudiante actualizado correctamente."

    def eliminar_estudiante(self, cedula) -> tuple:
        """Devuelve (ok, mensaje, nro_matriculas_eliminadas)."""
        e = self._dic_estudiantes().get(cedula)
        if not e:
            return False, "Estudiante no encontrado.", 0
        mats_rel = [m for m in self.data.matriculas if m.estudiante.cedula == cedula]
        for m in mats_rel:
            self.data.matriculas.remove(m)
        self.data.estudiantes.remove(e)
        self.data.guardar()
        return True, f"Estudiante '{e.nombre}' eliminado.", len(mats_rel)

    # ──────────────────────────────────────────────────────────────
    # Asignaturas
    # ──────────────────────────────────────────────────────────────

    def registrar_asignatura(self, codigo, nombre, docente, creditos) -> tuple:
        if codigo in self._dic_asignaturas():
            return False, "Ya existe una asignatura con ese código."
        a = Asignatura(codigo, nombre, docente, creditos)
        self.data.asignaturas.append(a)
        self.data.guardar()
        return True, f"Asignatura '{nombre}' registrada correctamente."

    def eliminar_asignatura(self, codigo) -> tuple:
        a = self._dic_asignaturas().get(codigo)
        if not a:
            return False, "Asignatura no encontrada.", 0
        mats_rel = [m for m in self.data.matriculas if m.asignatura.codigo == codigo]
        for m in mats_rel:
            self.data.matriculas.remove(m)
        self.data.asignaturas.remove(a)
        self.data.guardar()
        return True, f"Asignatura '{a.nombre}' eliminada.", len(mats_rel)

    # ──────────────────────────────────────────────────────────────
    # Matrículas
    # ──────────────────────────────────────────────────────────────

    def registrar_matricula(self, cedula, codigo, nota) -> tuple:
        e = self._dic_estudiantes().get(cedula)
        a = self._dic_asignaturas().get(codigo)
        if not e or not a:
            return False, "Estudiante o asignatura no encontrados."
        ya = any(m.estudiante.cedula == cedula and m.asignatura.codigo == codigo
                 for m in self.data.matriculas)
        if ya:
            return False, "El estudiante ya está matriculado en esa asignatura."
        m = Matricula(e, a, nota)
        self.data.matriculas.append(m)
        self.data.guardar()
        return True, (
            f"Matrícula registrada.\n\n"
            f"Estudiante : {e.nombre}\n"
            f"Asignatura : {a.nombre}\n"
            f"Nota       : {nota:.2f}  ->  {m.estado()}"
        )

    def editar_nota(self, cedula, codigo, nueva_nota) -> tuple:
        for m in self.data.matriculas:
            if m.estudiante.cedula == cedula and m.asignatura.codigo == codigo:
                m.nota = nueva_nota
                self.data.guardar()
                return True, "Nota actualizada correctamente."
        return False, "Matrícula no encontrada."

    def estudiantes_disponibles(self, codigo_asig) -> list:
        """Estudiantes que aún no están matriculados en la asignatura dada."""
        ya = {m.estudiante.cedula for m in self.data.matriculas
              if m.asignatura.codigo == codigo_asig}
        return [e for e in self.data.estudiantes if e.cedula not in ya]

    # ──────────────────────────────────────────────────────────────
    # Reportes
    # ──────────────────────────────────────────────────────────────

    def reporte_promedio(self, cedula, incluir_ponderado=True) -> str:
        e = self._dic_estudiantes().get(cedula)
        if not e:
            return "Estudiante no encontrado."
        mats = [m for m in self.data.matriculas if m.estudiante.cedula == cedula]
        if not mats:
            return f"El estudiante '{e.nombre}' no tiene notas registradas."

        prom_simple = sum(m.nota for m in mats) / len(mats)
        total_cred  = sum(m.asignatura.creditos for m in mats)
        prom_pond   = sum(m.nota * m.asignatura.creditos for m in mats) / total_cred if total_cred else 0

        lin = [
            "=" * 62, "  PROMEDIO DEL ESTUDIANTE", "=" * 62,
            f"  Estudiante : {e.nombre}",
            f"  Cedula     : {e.cedula}",
            f"  Carrera    : {e.carrera}",
            "-" * 62,
            f"  {'Asignatura':<26} {'Cred.':<7} {'Nota':<8} Estado",
            "-" * 62,
        ]
        for m in mats:
            lin.append(f"  {m.asignatura.nombre:<26} {m.asignatura.creditos:<7} {m.nota:<8.2f} {m.estado()}")
        lin += ["-" * 62, f"  Promedio simple    : {prom_simple:.2f}"]
        if incluir_ponderado:
            lin.append(f"  Promedio ponderado : {prom_pond:.2f}  (por creditos)")
        lin += [f"  Materias cursadas  : {len(mats)}", "=" * 62]
        return "\n".join(lin)

    def reporte_estados(self) -> str:
        if not self.data.matriculas:
            return "No hay matriculas registradas."
        aprobados  = [m for m in self.data.matriculas if m.nota >= NOTA_MINIMA_APROBACION]
        reprobados = [m for m in self.data.matriculas if m.nota <  NOTA_MINIMA_APROBACION]
        tasa = len(aprobados) / len(self.data.matriculas) * 100

        lin = ["=" * 62, "  REPORTE  APROBADOS / REPROBADOS", "=" * 62,
               f"\n  Aprobados ({len(aprobados)})", "  " + "-" * 58]
        if aprobados:
            lin.append(f"  {'Estudiante':<26} {'Asignatura':<26} Nota")
            for m in aprobados:
                lin.append(f"  {m.estudiante.nombre:<26} {m.asignatura.nombre:<26} {m.nota:.2f}")
        else:
            lin.append("  Ninguno.")

        lin += [f"\n  Reprobados ({len(reprobados)})", "  " + "-" * 58]
        if reprobados:
            lin.append(f"  {'Estudiante':<26} {'Asignatura':<26} Nota")
            for m in reprobados:
                lin.append(f"  {m.estudiante.nombre:<26} {m.asignatura.nombre:<26} {m.nota:.2f}")
        else:
            lin.append("  Ninguno.")

        lin += [f"\n  Tasa de aprobacion : {tasa:.1f}%", "=" * 62]
        return "\n".join(lin)

    def reporte_ranking(self) -> str:
        promedios = []
        for e in self.data.estudiantes:
            notas = [m.nota for m in self.data.matriculas if m.estudiante.cedula == e.cedula]
            if notas:
                promedios.append((e, sum(notas) / len(notas), len(notas)))
        if not promedios:
            return "No hay notas registradas para generar el ranking."
        promedios.sort(key=lambda x: x[1], reverse=True)
        lin = ["=" * 72, "  RANKING DE ESTUDIANTES", "=" * 72,
               f"  {'Pos':<5} {'Nombre':<26} {'Carrera':<21} {'Prom.':<8} Materias",
               "  " + "-" * 65]
        for i, (e, prom, n) in enumerate(promedios, 1):
            lin.append(f"  {i:<5} {e.nombre:<26} {e.carrera:<21} {prom:<8.2f} {n}")
        lin.append("=" * 72)
        return "\n".join(lin)

    def reporte_estadisticas(self) -> str:
        lin = [
            "=" * 52, "  ESTADISTICAS GENERALES", "=" * 52,
            f"  Periodo            : {PERIODO[0]}-{PERIODO[1]}",
            f"  Total estudiantes  : {len(self.data.estudiantes)}",
            f"  Total asignaturas  : {len(self.data.asignaturas)}",
            f"  Total matriculas   : {len(self.data.matriculas)}",
            f"  Carreras activas   : {len(self.data.carreras)}",
        ]
        if self.data.matriculas:
            notas     = [m.nota for m in self.data.matriculas]
            aprobados = sum(1 for n in notas if n >= NOTA_MINIMA_APROBACION)
            lin += [
                "  " + "-" * 48,
                f"  Nota maxima        : {max(notas):.2f}",
                f"  Nota minima        : {min(notas):.2f}",
                f"  Promedio general   : {sum(notas)/len(notas):.2f}",
                f"  Tasa de aprobacion : {aprobados/len(notas)*100:.1f}%",
            ]
        if self.data.carreras:
            lin.append("\n  Carreras registradas:")
            for c in sorted(self.data.carreras):
                lin.append(f"    - {c}")
        lin.append("=" * 52)
        return "\n".join(lin)

    # ──────────────────────────────────────────────────────────────
    # Helpers internos
    # ──────────────────────────────────────────────────────────────

    def _dic_estudiantes(self) -> dict:
        return {e.cedula: e for e in self.data.estudiantes}

    def _dic_asignaturas(self) -> dict:
        return {a.codigo: a for a in self.data.asignaturas}
