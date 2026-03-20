# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-
"""
view/pages.py
Paginas: Dashboard, Estudiantes, Asignaturas, Matriculas, Reportes.
CustomTkinter - backend intacto.
"""
import customtkinter as ctk
from tkinter import ttk
from view.dialogs import (
    DialogEstudiante, DialogAsignatura,
    DialogMatricula, DialogEditarNota,
    Confirm, Info
)

BG         = "#111820"
CARD_BG    = "#161f2c"
CARD2_BG   = "#1a2535"
ACCENT     = "#1f6feb"
ACCENT2    = "#388bfd"
SUCCESS    = "#2ea043"
DANGER     = "#da3633"
WARN       = "#d29922"
TEXT       = "#e6edf3"
TEXT_MUTED = "#6e7681"
BORDER     = "#21262d"

FONT_H1    = ("Segoe UI", 22, "bold")
FONT_H2    = ("Segoe UI", 15, "bold")
FONT_BODY  = ("Segoe UI", 12)
FONT_SMALL = ("Segoe UI", 10)


def _apply_tree_style(tree):
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Custom.Treeview",
        background=CARD2_BG, fieldbackground=CARD2_BG,
        foreground=TEXT, rowheight=34,
        font=("Segoe UI", 11),
        borderwidth=0, relief="flat"
    )
    style.configure("Custom.Treeview.Heading",
        background=CARD_BG, foreground=TEXT_MUTED,
        font=("Segoe UI", 10, "bold"),
        borderwidth=0, relief="flat"
    )
    style.map("Custom.Treeview",
        background=[("selected", ACCENT)],
        foreground=[("selected", "#ffffff")]
    )
    tree.configure(style="Custom.Treeview")


def _page_header(parent, title, subtitle=""):
    hdr = ctk.CTkFrame(parent, fg_color="transparent")
    ctk.CTkLabel(hdr, text=title, font=FONT_H1,
                 text_color=TEXT).pack(side="left")
    if subtitle:
        ctk.CTkLabel(hdr, text=subtitle, font=FONT_SMALL,
                     text_color=TEXT_MUTED).pack(
            side="left", padx=(12, 0), pady=(8, 0))
    return hdr


def _stat_card(parent, title, value, color=ACCENT):
    card = ctk.CTkFrame(parent, fg_color=CARD_BG, corner_radius=12)
    ctk.CTkLabel(card, text=value,
                 font=("Segoe UI", 32, "bold"),
                 text_color=color).pack(pady=(18, 2))
    ctk.CTkLabel(card, text=title,
                 font=FONT_SMALL,
                 text_color=TEXT_MUTED).pack(pady=(0, 18))
    return card


# =========================================================
# DASHBOARD
# =========================================================
class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent, ctrl):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.ctrl = ctrl
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        hdr = _page_header(self, "Dashboard", "Resumen del sistema")
        hdr.grid(row=0, column=0, sticky="w", padx=32, pady=(28, 20))

        self._stat_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._stat_frame.grid(row=1, column=0, sticky="ew",
                               padx=32, pady=(0, 20))
        for i in range(4):
            self._stat_frame.grid_columnconfigure(i, weight=1)

        log_frame = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12)
        log_frame.grid(row=2, column=0, sticky="nsew", padx=32, pady=(0, 28))
        log_frame.grid_columnconfigure(0, weight=1)
        log_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(log_frame, text="Top 5 - Ranking de Estudiantes",
                     font=FONT_H2, text_color=TEXT).grid(
            row=0, column=0, sticky="w", padx=20, pady=(16, 8))

        self._tree = ttk.Treeview(
            log_frame,
            columns=("pos", "nombre", "carrera", "prom"),
            show="headings"
        )
        for col, w, label in [
            ("pos", 50, "#"),
            ("nombre", 200, "Estudiante"),
            ("carrera", 180, "Carrera"),
            ("prom", 80, "Promedio")
        ]:
            self._tree.heading(col, text=label)
            self._tree.column(
                col, width=w,
                anchor="center" if col in ("pos", "prom") else "w")
        _apply_tree_style(self._tree)
        self._tree.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

    def refresh(self):
        for w in self._stat_frame.winfo_children():
            w.destroy()

        d = self.ctrl.data
        aprobados = sum(1 for m in d.matriculas if m.nota >= 7.0)

        stats = [
            ("Estudiantes", str(len(d.estudiantes)), ACCENT),
            ("Asignaturas", str(len(d.asignaturas)), "#9b59b6"),
            ("Matriculas",  str(len(d.matriculas)),  WARN),
            ("Aprobados",   str(aprobados),           SUCCESS),
        ]
        for i, (title, val, color) in enumerate(stats):
            card = _stat_card(self._stat_frame, title, val, color)
            card.grid(row=0, column=i, padx=6, sticky="ew")

        for row in self._tree.get_children():
            self._tree.delete(row)

        promedios = []
        for e in d.estudiantes:
            notas = [m.nota for m in d.matriculas
                     if m.estudiante.cedula == e.cedula]
            if notas:
                promedios.append((e, sum(notas) / len(notas)))
        promedios.sort(key=lambda x: x[1], reverse=True)
        for i, (e, prom) in enumerate(promedios[:5], 1):
            self._tree.insert("", "end",
                              values=(i, e.nombre, e.carrera, f"{prom:.2f}"))


# =========================================================
# ESTUDIANTES
# =========================================================
class EstudiantesPage(ctk.CTkFrame):
    def __init__(self, parent, ctrl):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.ctrl = ctrl
        self._todos = []
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        hdr = _page_header(self, "Estudiantes", "Gestion de alumnos")
        hdr.grid(row=0, column=0, sticky="w", padx=32, pady=(28, 0))

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, sticky="ew", padx=32, pady=(12, 10))
        bar.grid_columnconfigure(0, weight=1)

        self._search_var = ctk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._filter())
        ctk.CTkEntry(
            bar, textvariable=self._search_var,
            placeholder_text="  Buscar por nombre o cedula...",
            height=36, corner_radius=8,
            fg_color=CARD2_BG, border_color=BORDER,
            font=FONT_BODY
        ).grid(row=0, column=0, sticky="ew", padx=(0, 10))

        ctk.CTkButton(
            bar, text="+ Nuevo Estudiante", height=36,
            corner_radius=8, font=FONT_BODY,
            fg_color=ACCENT, hover_color=ACCENT2,
            command=self._nuevo
        ).grid(row=0, column=1)

        cols   = ("cedula", "nombre", "edad", "carrera", "email")
        hdrs   = ("Cedula", "Nombre", "Edad", "Carrera", "Email")
        widths = (110, 180, 60, 160, 180)

        tbl_frame = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12)
        tbl_frame.grid(row=2, column=0, sticky="nsew", padx=32, pady=(0, 12))
        tbl_frame.grid_rowconfigure(0, weight=1)
        tbl_frame.grid_columnconfigure(0, weight=1)

        self._tree = ttk.Treeview(tbl_frame, columns=cols, show="headings")
        for col, hdr, w in zip(cols, hdrs, widths):
            self._tree.heading(col, text=hdr)
            self._tree.column(
                col, width=w,
                anchor="center" if col == "edad" else "w")
        _apply_tree_style(self._tree)
        self._tree.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        sb = ctk.CTkScrollbar(tbl_frame, command=self._tree.yview)
        sb.grid(row=0, column=1, sticky="ns", pady=8)
        self._tree.configure(yscrollcommand=sb.set)

        btn_bar = ctk.CTkFrame(self, fg_color="transparent")
        btn_bar.grid(row=3, column=0, sticky="e", padx=32, pady=(0, 24))
        ctk.CTkButton(
            btn_bar, text="  Editar", width=110, height=34,
            corner_radius=8, fg_color=CARD2_BG,
            hover_color="#2a3a50", text_color=TEXT,
            command=self._editar
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            btn_bar, text="  Eliminar", width=110, height=34,
            corner_radius=8, fg_color="#3b1a1a",
            hover_color="#5c2626", text_color="#ff6b6b",
            command=self._eliminar
        ).pack(side="left", padx=4)

    def refresh(self):
        self._todos = list(self.ctrl.data.estudiantes)
        self._filter()

    def _filter(self):
        q = self._search_var.get().lower()
        for row in self._tree.get_children():
            self._tree.delete(row)
        for e in self._todos:
            if q in e.nombre.lower() or q in e.cedula.lower():
                self._tree.insert("", "end", iid=e.cedula,
                                  values=(e.cedula, e.nombre, e.edad,
                                          e.carrera, e.email))

    def _selected(self):
        sel = self._tree.selection()
        return sel[0] if sel else None

    def _nuevo(self):
        dlg = DialogEstudiante(self)
        self.wait_window(dlg)
        if dlg.result:
            ok, msg = self.ctrl.registrar_estudiante(*dlg.result)
            Info(self, msg)
            if ok:
                self.refresh()

    def _editar(self):
        cedula = self._selected()
        if not cedula:
            Info(self, "Selecciona un estudiante.")
            return
        e = self.ctrl._dic_estudiantes().get(cedula)
        dlg = DialogEstudiante(self, e)
        self.wait_window(dlg)
        if dlg.result:
            ok, msg = self.ctrl.editar_estudiante(*dlg.result)
            Info(self, msg)
            if ok:
                self.refresh()

    def _eliminar(self):
        cedula = self._selected()
        if not cedula:
            Info(self, "Selecciona un estudiante.")
            return
        e = self.ctrl._dic_estudiantes().get(cedula)
        if Confirm(self,
                   f"Eliminar a '{e.nombre}'?\nSe eliminaran sus matriculas."):
            ok, msg, _ = self.ctrl.eliminar_estudiante(cedula)
            Info(self, msg)
            if ok:
                self.refresh()


# =========================================================
# ASIGNATURAS
# =========================================================
class AsignaturasPage(ctk.CTkFrame):
    def __init__(self, parent, ctrl):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.ctrl = ctrl
        self._todos = []
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        hdr = _page_header(self, "Asignaturas", "Catalogo de materias")
        hdr.grid(row=0, column=0, sticky="w", padx=32, pady=(28, 0))

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, sticky="ew", padx=32, pady=(12, 10))
        bar.grid_columnconfigure(0, weight=1)

        self._sv = ctk.StringVar()
        self._sv.trace_add("write", lambda *_: self._filter())
        ctk.CTkEntry(
            bar, textvariable=self._sv,
            placeholder_text="  Buscar asignatura...",
            height=36, corner_radius=8,
            fg_color=CARD2_BG, border_color=BORDER,
            font=FONT_BODY
        ).grid(row=0, column=0, sticky="ew", padx=(0, 10))
        ctk.CTkButton(
            bar, text="+ Nueva Asignatura", height=36,
            corner_radius=8, font=FONT_BODY,
            fg_color=ACCENT, hover_color=ACCENT2,
            command=self._nueva
        ).grid(row=0, column=1)

        cols   = ("codigo", "nombre", "docente", "creditos")
        hdrs   = ("Codigo", "Nombre", "Docente", "Creditos")
        widths = (100, 200, 180, 80)

        tbl = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12)
        tbl.grid(row=2, column=0, sticky="nsew", padx=32, pady=(0, 12))
        tbl.grid_rowconfigure(0, weight=1)
        tbl.grid_columnconfigure(0, weight=1)

        self._tree = ttk.Treeview(tbl, columns=cols, show="headings")
        for c, h, w in zip(cols, hdrs, widths):
            self._tree.heading(c, text=h)
            self._tree.column(
                c, width=w,
                anchor="center" if c == "creditos" else "w")
        _apply_tree_style(self._tree)
        self._tree.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        sb = ctk.CTkScrollbar(tbl, command=self._tree.yview)
        sb.grid(row=0, column=1, sticky="ns", pady=8)
        self._tree.configure(yscrollcommand=sb.set)

        btn_bar = ctk.CTkFrame(self, fg_color="transparent")
        btn_bar.grid(row=3, column=0, sticky="e", padx=32, pady=(0, 24))
        ctk.CTkButton(
            btn_bar, text="  Eliminar", width=110, height=34,
            corner_radius=8, fg_color="#3b1a1a",
            hover_color="#5c2626", text_color="#ff6b6b",
            command=self._eliminar
        ).pack(side="left", padx=4)

    def refresh(self):
        self._todos = list(self.ctrl.data.asignaturas)
        self._filter()

    def _filter(self):
        q = self._sv.get().lower()
        for r in self._tree.get_children():
            self._tree.delete(r)
        for a in self._todos:
            if q in a.nombre.lower() or q in a.codigo.lower():
                self._tree.insert("", "end", iid=a.codigo,
                                  values=(a.codigo, a.nombre,
                                          a.docente, a.creditos))

    def _selected(self):
        sel = self._tree.selection()
        return sel[0] if sel else None

    def _nueva(self):
        dlg = DialogAsignatura(self)
        self.wait_window(dlg)
        if dlg.result:
            ok, msg = self.ctrl.registrar_asignatura(*dlg.result)
            Info(self, msg)
            if ok:
                self.refresh()

    def _eliminar(self):
        cod = self._selected()
        if not cod:
            Info(self, "Selecciona una asignatura.")
            return
        a = self.ctrl._dic_asignaturas().get(cod)
        if Confirm(self,
                   f"Eliminar '{a.nombre}'?\nSe eliminaran sus matriculas."):
            ok, msg, _ = self.ctrl.eliminar_asignatura(cod)
            Info(self, msg)
            if ok:
                self.refresh()


# =========================================================
# MATRICULAS
# =========================================================
class MatriculasPage(ctk.CTkFrame):
    def __init__(self, parent, ctrl):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.ctrl = ctrl
        self._todos = []
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        hdr = _page_header(self, "Matriculas", "Registro de notas")
        hdr.grid(row=0, column=0, sticky="w", padx=32, pady=(28, 0))

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, sticky="ew", padx=32, pady=(12, 10))
        bar.grid_columnconfigure(0, weight=1)

        self._sv = ctk.StringVar()
        self._sv.trace_add("write", lambda *_: self._filter())
        ctk.CTkEntry(
            bar, textvariable=self._sv,
            placeholder_text="  Buscar estudiante o asignatura...",
            height=36, corner_radius=8,
            fg_color=CARD2_BG, border_color=BORDER,
            font=FONT_BODY
        ).grid(row=0, column=0, sticky="ew", padx=(0, 10))
        ctk.CTkButton(
            bar, text="+ Nueva Matricula", height=36,
            corner_radius=8, font=FONT_BODY,
            fg_color=ACCENT, hover_color=ACCENT2,
            command=self._nueva
        ).grid(row=0, column=1)

        cols   = ("estudiante", "cedula", "asignatura",
                  "codigo", "nota", "estado")
        hdrs   = ("Estudiante", "Cedula", "Asignatura",
                  "Codigo", "Nota", "Estado")
        widths = (170, 110, 170, 90, 70, 90)

        tbl = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12)
        tbl.grid(row=2, column=0, sticky="nsew", padx=32, pady=(0, 12))
        tbl.grid_rowconfigure(0, weight=1)
        tbl.grid_columnconfigure(0, weight=1)

        self._tree = ttk.Treeview(tbl, columns=cols, show="headings")
        for c, h, w in zip(cols, hdrs, widths):
            self._tree.heading(c, text=h)
            self._tree.column(
                c, width=w,
                anchor="center" if c in (
                    "nota", "estado", "cedula", "codigo") else "w")
        _apply_tree_style(self._tree)
        self._tree.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        sb = ctk.CTkScrollbar(tbl, command=self._tree.yview)
        sb.grid(row=0, column=1, sticky="ns", pady=8)
        self._tree.configure(yscrollcommand=sb.set)

        btn_bar = ctk.CTkFrame(self, fg_color="transparent")
        btn_bar.grid(row=3, column=0, sticky="e", padx=32, pady=(0, 24))
        ctk.CTkButton(
            btn_bar, text="  Editar Nota", width=120, height=34,
            corner_radius=8, fg_color=CARD2_BG,
            hover_color="#2a3a50", text_color=TEXT,
            command=self._editar_nota
        ).pack(side="left", padx=4)

    def refresh(self):
        self._todos = list(self.ctrl.data.matriculas)
        self._filter()

    def _filter(self):
        q = self._sv.get().lower()
        for r in self._tree.get_children():
            self._tree.delete(r)
        for m in self._todos:
            if (q in m.estudiante.nombre.lower()
                    or q in m.asignatura.nombre.lower()):
                tag = "ap" if m.nota >= 7.0 else "rep"
                iid = f"{m.estudiante.cedula}__{m.asignatura.codigo}"
                self._tree.insert(
                    "", "end", iid=iid, tags=(tag,),
                    values=(m.estudiante.nombre, m.estudiante.cedula,
                            m.asignatura.nombre, m.asignatura.codigo,
                            f"{m.nota:.2f}", m.estado()))
        self._tree.tag_configure("ap",  foreground="#3fb950")
        self._tree.tag_configure("rep", foreground="#f85149")

    def _selected_mat(self):
        sel = self._tree.selection()
        if not sel:
            return None, None
        cedula, codigo = sel[0].split("__")
        return cedula, codigo

    def _nueva(self):
        dlg = DialogMatricula(self, self.ctrl)
        self.wait_window(dlg)
        if dlg.result:
            ok, msg = self.ctrl.registrar_matricula(*dlg.result)
            Info(self, msg)
            if ok:
                self.refresh()

    def _editar_nota(self):
        cedula, codigo = self._selected_mat()
        if not cedula:
            Info(self, "Selecciona una matricula.")
            return
        mat = next(
            (m for m in self._todos
             if m.estudiante.cedula == cedula
             and m.asignatura.codigo == codigo), None)
        dlg = DialogEditarNota(self, mat)
        self.wait_window(dlg)
        if dlg.result is not None:
            ok, msg = self.ctrl.editar_nota(cedula, codigo, dlg.result)
            Info(self, msg)
            if ok:
                self.refresh()


# =========================================================
# REPORTES
# =========================================================
class ReportesPage(ctk.CTkFrame):
    def __init__(self, parent, ctrl):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.ctrl = ctrl
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        hdr = _page_header(self, "Reportes", "Analisis y estadisticas")
        hdr.grid(row=0, column=0, sticky="w", padx=32, pady=(28, 16))

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=1, column=0, sticky="nsew", padx=32, pady=(0, 28))
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(main, fg_color=CARD_BG,
                             corner_radius=12, width=240)
        left.grid(row=0, column=0, sticky="ns", padx=(0, 16))
        left.grid_propagate(False)

        ctk.CTkLabel(left, text="Seleccionar reporte",
                     font=("Segoe UI", 11, "bold"),
                     text_color=TEXT_MUTED).pack(
            pady=(20, 12), padx=16, anchor="w")

        reports = [
            ("Estadisticas generales",  self._rep_estadisticas),
            ("Aprobados / Reprobados",  self._rep_estados),
            ("Ranking de estudiantes",  self._rep_ranking),
            ("Promedio por estudiante", self._rep_promedio),
        ]
        for label, cmd in reports:
            ctk.CTkButton(
                left, text=label, anchor="w",
                height=40, corner_radius=8,
                fg_color="transparent", hover_color=CARD2_BG,
                text_color=TEXT, font=FONT_BODY,
                command=cmd
            ).pack(fill="x", padx=10, pady=2)

        ctk.CTkFrame(left, height=1, fg_color=BORDER).pack(
            fill="x", padx=12, pady=12)
        ctk.CTkLabel(left, text="Estudiante (promedio):",
                     font=FONT_SMALL,
                     text_color=TEXT_MUTED).pack(padx=16, anchor="w")

        self._ced_var = ctk.StringVar()
        self._combo = ctk.CTkComboBox(
            left, variable=self._ced_var, values=[],
            width=210, fg_color=CARD2_BG, border_color=BORDER,
            font=FONT_SMALL)
        self._combo.pack(padx=16, pady=(4, 20))

        right = ctk.CTkFrame(main, fg_color=CARD_BG, corner_radius=12)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)

        self._txt = ctk.CTkTextbox(
            right, font=("Courier New", 11),
            fg_color=CARD_BG, text_color=TEXT,
            corner_radius=12, wrap="none")
        self._txt.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)
        self._txt.insert("end",
                         "\n  Selecciona un reporte del panel izquierdo.\n")
        self._txt.configure(state="disabled")

    def refresh(self):
        names = [f"{e.cedula} - {e.nombre}"
                 for e in self.ctrl.data.estudiantes]
        self._combo.configure(values=names)
        if names:
            self._combo.set(names[0])

    def _show(self, text):
        self._txt.configure(state="normal")
        self._txt.delete("1.0", "end")
        self._txt.insert("end", "\n" + text + "\n")
        self._txt.configure(state="disabled")

    def _rep_estadisticas(self): self._show(self.ctrl.reporte_estadisticas())
    def _rep_estados(self):      self._show(self.ctrl.reporte_estados())
    def _rep_ranking(self):      self._show(self.ctrl.reporte_ranking())

    def _rep_promedio(self):
        val = self._ced_var.get()
        if not val:
            Info(self, "Selecciona un estudiante.")
            return
        cedula = val.split(" - ")[0].strip()
        self._show(self.ctrl.reporte_promedio(cedula))

