# -*- coding: utf-8 -*-
"""
Vue du tableau de bord (Dashboard)
"""
try:
    import customtkinter as ctk
    from tkinter import ttk
except Exception:
    import tkinter as ctk
    from tkinter import ttk

from ..controllers.dashboard_controller import DashboardController

Frame = ctk.CTkFrame if hasattr(ctk, 'CTkFrame') else ctk.Frame
Label = ctk.CTkLabel if hasattr(ctk, 'CTkLabel') else ctk.Label


class DashboardView(Frame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.ctrl = DashboardController(db)
        self.build()

    def build(self):
        # titres
        title = Label(self, text='Tableau de bord', font=('Helvetica', 18))
        title.pack(pady=10)

        # statuts chambres
        stats = self.ctrl.room_status_counts()
        frame_stats = Frame(self)
        frame_stats.pack(padx=10, pady=10, fill='x')
        for k, v in stats.items():
            card = Frame(frame_stats, width=180, height=90)
            card.pack(side='left', expand=True, fill='both', padx=8, pady=4)
            card.pack_propagate(False)
            Label(card, text=k, font=('Helvetica', 14, 'bold')).pack(pady=(12, 0))
            Label(card, text=str(v), font=('Helvetica', 22)).pack(pady=(4, 10))

        # revenus
        rev_day = self.ctrl.revenue(1)
        rev_week = self.ctrl.revenue(7)
        rev_month = self.ctrl.revenue(30)
        frame_rev = Frame(self)
        frame_rev.pack(padx=10, pady=10, fill='x')
        for label, value in [("Aujourd'hui", rev_day), ('7 jours', rev_week), ('30 jours', rev_month)]:
            card = Frame(frame_rev, width=200, height=100)
            card.pack(side='left', expand=True, fill='both', padx=8, pady=4)
            card.pack_propagate(False)
            Label(card, text=f'Revenu {label}', font=('Helvetica', 13, 'bold')).pack(pady=(12, 0))
            Label(card, text=f'{value:,.0f} Ar', font=('Helvetica', 18)).pack(pady=(4, 10))

        # arrivées/départs
        arrivals, departures = self.ctrl.todays_arrivals_departures()
        frame_ad = Frame(self)
        frame_ad.pack(padx=10, pady=10, fill='x')
        for label, value in [("Arrivées aujourd'hui", len(arrivals)), ("Départs aujourd'hui", len(departures))]:
            card = Frame(frame_ad, width=220, height=90)
            card.pack(side='left', expand=True, fill='both', padx=8, pady=4)
            card.pack_propagate(False)
            Label(card, text=label, font=('Helvetica', 13, 'bold')).pack(pady=(14, 0))
            Label(card, text=str(value), font=('Helvetica', 20)).pack(pady=(4, 10))

        # taux d'occupation
        rate = self.ctrl.occupancy_rate()
        card = Frame(self, width=300, height=110)
        card.pack(pady=16)
        card.pack_propagate(False)
        Label(card, text='Taux d\'occupation', font=('Helvetica', 14, 'bold')).pack(pady=(16, 0))
        Label(card, text=f'{rate} %', font=('Helvetica', 24)).pack(pady=(4, 12))
