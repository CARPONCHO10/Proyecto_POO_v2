# -*- coding: utf-8 -*-
import customtkinter as ctk
from model.data_manager import DataManager
from controller.controller import Controller
from view.main_window import MainWindow

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

data = DataManager()
data.cargar()

controller = Controller(data)

app = ctk.CTk()
win = MainWindow(app, controller)
app.mainloop()
