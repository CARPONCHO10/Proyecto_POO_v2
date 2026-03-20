# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-
"""
view/dialogs.py
Ventanas de dialogo modernas con CustomTkinter.
"""
import customtkinter as ctk
from utils.validators import validar_email, validar_cedula

BG         = "#111820"
CARD_BG    = "#161f2c"
CARD2_BG   = "#1a2535"
ACCENT     = "#1f6feb"
ACCENT2    = "#388bfd"
TEXT       = "#e6edf3"
TEXT_MUTED = "#6e7681"
BORDER     = "#21262d"
FONT       = ("Segoe UI", 12)
FONT_SM    = ("Segoe UI", 10)


def _field(parent, label, **entry_kwargs):
    ctk.CTkLabel(parent, text=label, font=FONT_SM,
                 text_color=TEXT_MUTED, anchor="w").pack(
        fill="x", pady=(8, 2))
    e = ctk.CTkEntry(
        parent, height=36, corner_radius=8,
        fg_color=CARD2_BG, border_color=BORDER,
        text_color=TEXT, font=FONT, **entry_kwargs)
    e.pack(fill="x")
    return e


def Info(parent, msg):
    dlg = ctk.CTkToplevel(parent)
    dlg.title("Informacion")
    dlg.geometry("380x160")
    dlg.resizable(False, False)
    dlg.configure(fg_color=CARD_BG)
    dlg.grab_set()
    dlg.lift()
    dlg.focus_force()
    ctk.CTkLabel(dlg, text=msg, font=FONT, text_color=TEXT,
                 wraplength=340).pack(expand=True, pady=(24, 12), padx=24)
    ctk.CTkButton(dlg, text="Aceptar", height=36, corner_radius=8,
                  fg_color=ACCENT, hover_color=ACCENT2,
                  command=dlg.destroy).pack(pady=(0, 20))
    dlg.wait_window()


def Confirm(parent, msg):
    result = [False]
    dlg = ctk.CTkToplevel(parent)
    dlg.title("Confirmar")
    dlg.geometry("400x180")
    dlg.resizable(False, False)
    dlg.configure(fg_color=CARD_BG)
    dlg.grab_set()
    dlg.lift()
    dlg.focus_force()
    ctk.CTkLabel(dlg, text=msg, font=FONT, text_color=TEXT,
                 wraplength=360).pack(expand=True, pady=(24, 12), padx=24)

    btn_row = ctk.CTkFrame(dlg, fg_color="transparent")
    btn_row.pack(pady=(0, 20))

    def ok():
        result[0] = True
        dlg.destroy()

    ctk.CTkButton(btn_row, text="Cancelar", width=110, height=36,
                  corner_radius=8, fg_color=CARD2_BG,
                  hover_color="#2a3a50", text_color=TEXT,
                  command=dlg.destroy).pack(side="left", padx=6)
    ctk.CTkButton(btn_row, text="Eliminar", width=110, height=36,
                  corner_radius=8, fg_color="#5c1a1a",
                  hover_color="#7a2020", text_color="#ff6b6b",
                  command=ok).pack(side="left", padx=6)
    dlg.wait_window()
    return result[0]


class _BaseDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, width=420, height=460):
        super().__init__(parent)
        self.title(title)
        self.geometry(f"{width}x{height}")
        self.resizable(False, False)
        self.configure(fg_color=CARD_BG)
        self.grab_set()
        self.lift()
        self.focus_force()
        self.result = None

        self._err_var = ctk.StringVar()

        ctk.CTkLabel(self, text=title,
                     font=("Segoe UI", 16, "bold"),
                     text_color=TEXT).pack(
            pady=(22, 4), padx=24, anchor="w")
        ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(
            fill="x", padx=24, pady=(4, 12))

        self._form = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=CARD2_BG)
        self._form.pack(fill="both", expand=True, padx=24)

        ctk.CTkLabel(self, textvariable=self._err_var,
                     text_color="#f85149",
                     font=FONT_SM).pack(pady=(4, 0))

        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(pady=(8, 20))
        ctk.CTkButton(btn_row, text="Cancelar", width=110, height=36,
                      corner_radius=8, fg_color=CARD2_BG,
                      hover_color="#2a3a50", text_color=TEXT,
                      command=self.destroy).pack(side="left", padx=6)
        ctk.CTkButton(btn_row, text="Guardar", width=110, height=36,
                      corner_radius=8, fg_color=ACCENT,
                      hover_color=ACCENT2,
                      command=self._guardar).pack(side="left", padx=6)

    def _guardar(self):
        pass

    def _err(self, msg):
        self._err_var.set(msg)


# â”€â”€ Dialogo Estudiante â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
class DialogEstudiante(_BaseDialog):
    def __init__(self, parent, estudiante=None):
        titulo = "Nuevo Estudiante" if estudiante is None else "Editar Estudiante"
        super().__init__(parent, titulo)
        f = self._form
        self._e_cedula  = _field(f, "Cedula")
        self._e_nombre  = _field(f, "Nombre completo")
        self._e_edad    = _field(f, "Edad")
        self._e_carrera = _field(f, "Carrera")
        self._e_email   = _field(f, "Correo electronico")

        if estudiante:
            self._e_cedula.insert(0, estudiante.cedula)
            self._e_cedula.configure(state="disabled")
            self._e_nombre.insert(0, estudiante.nombre)
            self._e_edad.insert(0, str(estudiante.edad))
            self._e_carrera.insert(0, estudiante.carrera)
            self._e_email.insert(0, estudiante.email)

    def _guardar(self):
        cedula  = self._e_cedula.get().strip()
        nombre  = self._e_nombre.get().strip()
        edad_s  = self._e_edad.get().strip()
        carrera = self._e_carrera.get().strip()
        email   = self._e_email.get().strip()

        if not all([cedula, nombre, edad_s, carrera, email]):
            self._err("Todos los campos son obligatorios.")
            return
        if not validar_cedula(cedula):
            self._err("Cedula invalida (6-13 digitos).")
            return
        if not edad_s.isdigit() or not (14 <= int(edad_s) <= 100):
            self._err("Edad debe ser un numero entre 14 y 100.")
            return
        if not validar_email(email):
            self._err("Correo electronico invalido.")
            return

        self.result = (cedula, nombre, int(edad_s), carrera, email)
        self.destroy()


# â”€â”€ Dialogo Asignatura â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
class DialogAsignatura(_BaseDialog):
    def __init__(self, parent):
        super().__init__(parent, "Nueva Asignatura", height=360)
        f = self._form
        self._e_codigo   = _field(f, "Codigo")
        self._e_nombre   = _field(f, "Nombre de la asignatura")
        self._e_docente  = _field(f, "Docente responsable")
        self._e_creditos = _field(f, "Creditos")

    def _guardar(self):
        cod   = self._e_codigo.get().strip().upper()
        nom   = self._e_nombre.get().strip()
        doc   = self._e_docente.get().strip()
        creds = self._e_creditos.get().strip()

        if not all([cod, nom, doc, creds]):
            self._err("Todos los campos son obligatorios.")
            return
        if not creds.isdigit() or not (1 <= int(creds) <= 10):
            self._err("Creditos debe ser un numero entre 1 y 10.")
            return

        self.result = (cod, nom, doc, int(creds))
        self.destroy()


# â”€â”€ Dialogo Matricula â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
class DialogMatricula(_BaseDialog):
    def __init__(self, parent, ctrl):
        super().__init__(parent, "Nueva Matricula", height=380)
        self._ctrl = ctrl
        f = self._form

        ctk.CTkLabel(f, text="Asignatura", font=FONT_SM,
                     text_color=TEXT_MUTED, anchor="w").pack(
            fill="x", pady=(8, 2))
        asigs = ctrl.data.asignaturas
        self._asig_map = {
            f"{a.codigo} - {a.nombre}": a.codigo for a in asigs}
        keys = list(self._asig_map.keys())
        self._asig_var = ctk.StringVar(value=keys[0] if keys else "")
        self._combo_asig = ctk.CTkComboBox(
            f, variable=self._asig_var, values=keys,
            fg_color=CARD2_BG, border_color=BORDER, font=FONT,
            command=self._on_asig_change)
        self._combo_asig.pack(fill="x")

        ctk.CTkLabel(f, text="Estudiante", font=FONT_SM,
                     text_color=TEXT_MUTED, anchor="w").pack(
            fill="x", pady=(8, 2))
        self._est_var = ctk.StringVar()
        self._combo_est = ctk.CTkComboBox(
            f, variable=self._est_var, values=[],
            fg_color=CARD2_BG, border_color=BORDER, font=FONT)
        self._combo_est.pack(fill="x")

        self._e_nota = _field(f, "Nota (0.00 - 10.00)")
        self._on_asig_change("")

    def _on_asig_change(self, _):
        cod = self._asig_map.get(self._asig_var.get())
        if not cod:
            return
        disponibles = self._ctrl.estudiantes_disponibles(cod)
        opts = [f"{e.cedula} - {e.nombre}" for e in disponibles]
        self._combo_est.configure(values=opts)
        self._est_var.set(opts[0] if opts else "")

    def _guardar(self):
        asig_val = self._asig_var.get()
        est_val  = self._est_var.get()
        nota_s   = self._e_nota.get().strip()

        if not asig_val or not est_val:
            self._err("Selecciona asignatura y estudiante.")
            return
        try:
            nota = float(nota_s)
            assert 0 <= nota <= 10
        except Exception:
            self._err("Nota debe ser un numero entre 0 y 10.")
            return

        cedula = est_val.split(" - ")[0].strip()
        codigo = self._asig_map.get(asig_val)
        self.result = (cedula, codigo, nota)
        self.destroy()


# â”€â”€ Dialogo Editar Nota â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
class DialogEditarNota(_BaseDialog):
    def __init__(self, parent, matricula):
        super().__init__(parent, "Editar Nota", height=280)
        self.result = None
        f = self._form
        ctk.CTkLabel(
            f, text=f"Estudiante: {matricula.estudiante.nombre}",
            font=FONT, text_color=TEXT_MUTED
        ).pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(
            f, text=f"Asignatura: {matricula.asignatura.nombre}",
            font=FONT, text_color=TEXT_MUTED
        ).pack(anchor="w")
        self._e_nota = _field(f, "Nueva nota (0.00 - 10.00)")
        self._e_nota.insert(0, f"{matricula.nota:.2f}")

    def _guardar(self):
        try:
            nota = float(self._e_nota.get().strip())
            assert 0 <= nota <= 10
        except Exception:
            self._err("Nota debe ser un numero entre 0 y 10.")
            return
        self.result = nota
        self.destroy()

