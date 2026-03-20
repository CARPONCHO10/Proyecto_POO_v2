# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-
"""
view/main_window.py
Ventana principal con barra lateral de navegacion - CustomTkinter.
"""
import customtkinter as ctk
from view.pages import (
    DashboardPage, EstudiantesPage,
    AsignaturasPage, MatriculasPage, ReportesPage
)

SIDEBAR_BG  = "#0f1923"
SIDEBAR_W   = 220
ACCENT      = "#1f6feb"
TEXT_MUTED  = "#6e7681"
TEXT_LIGHT  = "#e6edf3"

NAV_ITEMS = [
    ("dashboard",   "Inicio",        "dashboard"),
    ("estudiantes", "Estudiantes",   "estudiantes"),
    ("asignaturas", "Asignaturas",   "asignaturas"),
    ("matriculas",  "Matriculas",    "matriculas"),
    ("reportes",    "Reportes",      "reportes"),
]

NAV_ICONS = {
    "dashboard":   "  \U0001f3e0",
    "estudiantes": "  \U0001f393",
    "asignaturas": "  \U0001f4da",
    "matriculas":  "  \U0001f4cb",
    "reportes":    "  \U0001f4ca",
}


class MainWindow:
    def __init__(self, root, controller):
        self.root = root
        self.ctrl = controller
        self._active_key = "dashboard"

        self._setup_window()
        self._build_sidebar()
        self._build_content_area()
        self._build_pages()
        self._nav_to("dashboard")

    def _setup_window(self):
        self.root.title("Sistema Academico")
        self.root.geometry("1140x700")
        self.root.minsize(900, 600)
        self.root.configure(fg_color="#111820")
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

    def _build_sidebar(self):
        sb = ctk.CTkFrame(
            self.root, width=SIDEBAR_W,
            fg_color=SIDEBAR_BG, corner_radius=0
        )
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        sb.grid_rowconfigure(10, weight=1)

        logo = ctk.CTkFrame(sb, fg_color="transparent")
        logo.grid(row=0, column=0, padx=20, pady=(28, 8), sticky="ew")
        ctk.CTkLabel(logo, text="\u25c8", font=("Segoe UI", 28),
                     text_color=ACCENT).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(logo, text="SisAcad",
                     font=("Segoe UI", 17, "bold"),
                     text_color=TEXT_LIGHT).pack(side="left")

        ctk.CTkFrame(sb, height=1, fg_color="#1e2d3d").grid(
            row=1, column=0, sticky="ew", padx=16, pady=(4, 16))

        ctk.CTkLabel(sb, text="NAVEGACION",
                     font=("Segoe UI", 10),
                     text_color=TEXT_MUTED).grid(
            row=2, column=0, sticky="w", padx=24, pady=(0, 6))

        self._nav_buttons = {}
        for idx, (_, label, key) in enumerate(NAV_ITEMS):
            icon = NAV_ICONS[key]
            btn = ctk.CTkButton(
                sb,
                text=f"{icon}   {label}",
                anchor="w",
                height=42,
                corner_radius=10,
                font=("Segoe UI", 13),
                fg_color="transparent",
                hover_color="#1a2535",
                text_color=TEXT_MUTED,
                command=lambda k=key: self._nav_to(k)
            )
            btn.grid(row=3 + idx, column=0, padx=12, pady=2, sticky="ew")
            self._nav_buttons[key] = btn

        ctk.CTkFrame(sb, height=1, fg_color="#1e2d3d").grid(
            row=11, column=0, sticky="ew", padx=16, pady=(0, 10))
        ctk.CTkLabel(sb, text="v1.0  |  POO 2026-A",
                     font=("Segoe UI", 10),
                     text_color=TEXT_MUTED).grid(row=12, column=0, pady=(0, 18))

    def _build_content_area(self):
        self.content = ctk.CTkFrame(
            self.root, fg_color="#111820", corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

    def _build_pages(self):
        self.pages = {}
        classes = {
            "dashboard":   DashboardPage,
            "estudiantes": EstudiantesPage,
            "asignaturas": AsignaturasPage,
            "matriculas":  MatriculasPage,
            "reportes":    ReportesPage,
        }
        for key, cls in classes.items():
            page = cls(self.content, self.ctrl)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[key] = page

    def _nav_to(self, key):
        if self._active_key in self._nav_buttons:
            self._nav_buttons[self._active_key].configure(
                fg_color="transparent", text_color=TEXT_MUTED)
        self._active_key = key
        self._nav_buttons[key].configure(
            fg_color="#1a2d45", text_color=TEXT_LIGHT)
        page = self.pages[key]
        page.tkraise()
        if hasattr(page, "refresh"):
            page.refresh()

