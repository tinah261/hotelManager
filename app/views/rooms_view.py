# -*- coding: utf-8 -*-
"""
Vue pour la gestion des chambres : liste et ajout
"""
try:
    import customtkinter as ctk
    from tkinter import ttk
except Exception:
    import tkinter as ctk
    from tkinter import ttk

from ..controllers.room_controller import RoomController

Frame = ctk.CTkFrame if hasattr(ctk, 'CTkFrame') else ctk.Frame
Label = ctk.CTkLabel if hasattr(ctk, 'CTkLabel') else ctk.Label
Button = ctk.CTkButton if hasattr(ctk, 'CTkButton') else ctk.Button
Entry = ctk.CTkEntry if hasattr(ctk, 'CTkEntry') else ctk.Entry


class RoomsView(Frame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.ctrl = RoomController(db)
        self.build()

    def build(self):
        title = Label(self, text='Gestion des chambres', font=('Helvetica', 18))
        title.pack(pady=10)

        # treeview des chambres
        cols = ('id', 'number', 'type', 'capacity', 'price', 'status')
        self.tree = ttk.Treeview(self, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c)
        self.tree.pack(expand=True, fill='both', padx=10, pady=10)

        self.refresh_list()

        # formulaire ajout
        frm = Frame(self)
        frm.pack(fill='x', padx=10, pady=10)
        Label(frm, text='Type:').pack(side='left', padx=4)
        self.e_type = Entry(frm, width=100)
        self.e_type.pack(side='left', padx=4)
        Label(frm, text='Capacité:').pack(side='left', padx=4)
        self.e_capacity = Entry(frm, width=40)
        self.e_capacity.pack(side='left', padx=4)
        Label(frm, text='Prix (Ariary):').pack(side='left', padx=4)
        self.e_price = Entry(frm, width=80)
        self.e_price.pack(side='left', padx=4)
        Label(frm, text='Statut:').pack(side='left', padx=4)
        self.e_status = Entry(frm, width=100)
        self.e_status.pack(side='left', padx=4)

        btn = Button(frm, text='Ajouter chambre', command=self.add_room)
        btn.pack(side='left', padx=8)

    def refresh_list(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for r in self.ctrl.list_rooms():
            self.tree.insert('', 'end', values=(r['id'], r['number'], r['type'], r['capacity'], r['price'], r['status']))

    def add_room(self):
        try:
            type_ = self.e_type.get().strip() or 'Standard'
            capacity = int(self.e_capacity.get() or 1)
            price = float(self.e_price.get() or 0)
            status = self.e_status.get().strip() or 'Libre'
            self.ctrl.add_room('', type_, capacity, price, status)
            from tkinter import messagebox
            messagebox.showinfo('Succès', 'Chambre ajoutée')
            self.refresh_list()
            # vider champs
            self.e_type.delete(0, 'end')
            self.e_capacity.delete(0, 'end')
            self.e_price.delete(0, 'end')
            self.e_status.delete(0, 'end')
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror('Erreur', str(e))
