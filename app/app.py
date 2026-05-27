# -*- coding: utf-8 -*-
"""
Classe principale de l'application : construction de l'interface
"""
import os
import sqlite3
from pathlib import Path
try:
    import customtkinter as ctk
except Exception:
    import tkinter as ctk  # fallback, API different but we'll use minimal features

from .database import Database
from .views.dashboard_view import DashboardView
from .views.reservations_view import ReservationsView
from .views.rooms_view import RoomsView

Button = ctk.CTkButton if hasattr(ctk, 'CTkButton') else ctk.Button
Frame = ctk.CTkFrame if hasattr(ctk, 'CTkFrame') else ctk.Frame
Label = ctk.CTkLabel if hasattr(ctk, 'CTkLabel') else ctk.Label
Entry = ctk.CTkEntry if hasattr(ctk, 'CTkEntry') else ctk.Entry
Switch = ctk.CTkSwitch if hasattr(ctk, 'CTkSwitch') else None


class App:
    def __init__(self):
        # dossier de travail
        self.root_path = Path(__file__).resolve().parent.parent
        self.data_dir = self.root_path / 'data'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.data_dir / 'hotel.db'

        # initialiser la DB
        self.db = Database(str(self.db_path))

        # initialiser GUI
        try:
            ctk.set_appearance_mode("System")
            ctk.set_default_color_theme("blue")
        except Exception:
            pass

        self.root = ctk.CTk() if hasattr(ctk, 'CTk') else ctk.Tk()
        self.root.title("HotelManager - Gestion hôtelière")
        self.root.geometry("1000x650")

        # layout : sidebar + main
        self.sidebar = Frame(self.root, width=200)
        self.sidebar.pack(side='left', fill='y')

        self.container = Frame(self.root)
        self.container.pack(side='right', expand=True, fill='both')

        # boutons
        btn_dashboard = Button(self.sidebar, text='Tableau de bord', command=self.show_dashboard)
        btn_reserv = Button(self.sidebar, text='Réservations', command=self.show_reservations)
        btn_rooms = Button(self.sidebar, text='Chambres', command=self.show_rooms)
        btn_dashboard.pack(pady=10, padx=10)
        btn_reserv.pack(pady=10, padx=10)
        btn_rooms.pack(pady=10, padx=10)

        # toggle thème
        self.theme_var = ctk.StringVar(value='Light') if hasattr(ctk, 'StringVar') else None
        try:
            if Switch:
                theme_toggle = Switch(self.sidebar, text='Mode sombre', command=self.toggle_theme)
                theme_toggle.pack(pady=20, padx=10)
        except Exception:
            pass

        # frames
        self.current_view = None

    def toggle_theme(self):
        try:
            mode = 'dark' if ctk.get_appearance_mode() == 'Light' else 'light'
            ctk.set_appearance_mode(mode)
        except Exception:
            pass

    def clear_container(self):
        for w in list(self.container.pack_slaves()):
            w.destroy()

    def show_dashboard(self):
        self.clear_container()
        view = DashboardView(self.container, self.db)
        view.pack(expand=True, fill='both')
        self.current_view = view

    def show_reservations(self):
        self.clear_container()
        view = ReservationsView(self.container, self.db)
        view.pack(expand=True, fill='both')
        self.current_view = view

    def show_rooms(self):
        self.clear_container()
        view = RoomsView(self.container, self.db)
        view.pack(expand=True, fill='both')
        self.current_view = view

    def run(self):
        # afficher tableau de bord par défaut
        self.show_dashboard()
        self.root.mainloop()
