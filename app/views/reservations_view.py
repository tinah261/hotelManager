# -*- coding: utf-8 -*-
"""
Vue pour la gestion des réservations
"""
try:
    import customtkinter as ctk
    from tkinter import ttk, simpledialog, messagebox
    import tkinter as tk
except Exception:
    import tkinter as ctk
    from tkinter import ttk, simpledialog, messagebox
    import tkinter as tk

try:
    from tkcalendar import DateEntry
    TKCALENDAR_AVAILABLE = True
except Exception:
    DateEntry = None
    TKCALENDAR_AVAILABLE = False

import datetime

from ..controllers.reservation_controller import ReservationController

Frame = ctk.CTkFrame if hasattr(ctk, 'CTkFrame') else ctk.Frame
Label = ctk.CTkLabel if hasattr(ctk, 'CTkLabel') else ctk.Label
Button = ctk.CTkButton if hasattr(ctk, 'CTkButton') else ctk.Button
Entry = ctk.CTkEntry if hasattr(ctk, 'CTkEntry') else ctk.Entry


class ReservationsView(Frame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.ctrl = ReservationController(db)
        self.build()

    def build(self):
        title = Label(self, text='Réservations', font=('Helvetica', 18))
        title.pack(pady=10)

        # liste
        cols = ('id', 'client', 'room', 'start', 'end', 'guests', 'status')
        self.tree = ttk.Treeview(self, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c)
        self.tree.pack(expand=True, fill='both', padx=10, pady=10)

        self.refresh_tree()

        # formulaire : choisir type -> proposer chambres disponibles
        frm = Frame(self)
        frm.pack(fill='x', padx=10, pady=10)
        Label(frm, text='Nom client:').pack(side='left', padx=4)
        self.e_first_name = Entry(frm, width=100)
        self.e_first_name.pack(side='left', padx=4)
        Label(frm, text='Prénom:').pack(side='left', padx=4)
        self.e_last_name = Entry(frm, width=100)
        self.e_last_name.pack(side='left', padx=4)
        Label(frm, text='Téléphone:').pack(side='left', padx=4)
        self.e_phone = Entry(frm, width=100)
        self.e_phone.pack(side='left', padx=4)
        Label(frm, text='Email:').pack(side='left', padx=4)
        self.e_email = Entry(frm, width=140)
        self.e_email.pack(side='left', padx=4)

        frm2 = Frame(self)
        frm2.pack(fill='x', padx=10, pady=10)
        Label(frm2, text='Type chambre:').pack(side='left', padx=4)
        self.cb_type = ttk.Combobox(frm2, values=['Simple', 'Double', 'Suite', 'Autre'], width=10)
        self.cb_type.current(0)
        self.cb_type.pack(side='left', padx=4)
        Label(frm2, text='Début:').pack(side='left', padx=4)
        if TKCALENDAR_AVAILABLE:
            self.e_start = DateEntry(
                frm2,
                width=12,
                background='darkblue',
                foreground='white',
                borderwidth=2,
                mindate=datetime.date.today(),
                date_pattern='dd/mm/yyyy'
            )
        else:
            self.e_start = Entry(frm2, width=90)
            self.e_start.bind('<Button-1>', lambda e: self.open_date_picker(self.e_start))
        self.e_start.pack(side='left', padx=4)

        Label(frm2, text='Fin:').pack(side='left', padx=4)
        if TKCALENDAR_AVAILABLE:
            self.e_end = DateEntry(
                frm2,
                width=12,
                background='darkblue',
                foreground='white',
                borderwidth=2,
                mindate=datetime.date.today(),
                date_pattern='dd/mm/yyyy'
            )
        else:
            self.e_end = Entry(frm2, width=90)
            self.e_end.bind('<Button-1>', lambda e: self.open_date_picker(self.e_end))
        self.e_end.pack(side='left', padx=4)

        self.set_dates(0, 1)
        btn_find = Button(frm2, text='Chercher chambres disponibles', command=self.find_available)
        btn_find.pack(side='left', padx=6)

        # selection chambre disponible
        frm2 = Frame(self)
        frm2.pack(fill='x', padx=10, pady=6)
        Label(frm2, text='Chambre disponible:').pack(side='left', padx=4)
        self.cb_room = ttk.Combobox(frm2, values=[], width=12)
        self.cb_room.pack(side='left', padx=4)
        Label(frm2, text='Nb personnes:').pack(side='left', padx=4)
        self.e_guests = Entry(frm2, width=40)
        self.e_guests.insert(0, '1')
        self.e_guests.pack(side='left', padx=4)
        btn_create = Button(frm2, text='Créer réservation', command=self.create_reservation)
        btn_create.pack(side='left', padx=6)

        # actions sur réservation sélectionnée
        frm3 = Frame(self)
        frm3.pack(fill='x', padx=10, pady=6)
        btn_confirm = Button(frm3, text='Confirmer', command=self.action_confirm)
        btn_cancel = Button(frm3, text='Annuler', command=self.action_cancel)
        btn_checkin = Button(frm3, text='Check-in', command=self.action_checkin)
        btn_checkout = Button(frm3, text='Check-out', command=self.action_checkout)
        btn_delete = Button(frm3, text='Supprimer', command=self.action_delete)
        btn_confirm.pack(side='left', padx=6)
        btn_cancel.pack(side='left', padx=6)
        btn_checkin.pack(side='left', padx=6)
        btn_checkout.pack(side='left', padx=6)
        btn_delete.pack(side='left', padx=6)

    def refresh_tree(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for r in self.ctrl.list_reservations():
            client = f"{r['first_name']} {r['last_name']}" if r['first_name'] else ''
            self.tree.insert('', 'end', values=(r['id'], client, r['room_number'], r['start_date'], r['end_date'], r['guests'], r['status']))

    def set_dates(self, start_offset, end_offset):
        today = datetime.date.today()
        start_date = today + datetime.timedelta(days=start_offset)
        end_date = today + datetime.timedelta(days=end_offset)
        if TKCALENDAR_AVAILABLE:
            self.e_start.set_date(start_date)
            self.e_end.set_date(end_date)
        else:
            self.e_start.delete(0, 'end')
            self.e_end.delete(0, 'end')
            self.e_start.insert(0, start_date.isoformat())
            self.e_end.insert(0, end_date.isoformat())

    def parse_date(self, date_value):
        if isinstance(date_value, datetime.date):
            return date_value
        if '/' in date_value:
            return datetime.datetime.strptime(date_value, '%d/%m/%Y').date()
        return datetime.date.fromisoformat(date_value)

    def normalize_date_for_search(self, value):
        if not value:
            raise ValueError('Date vide')
        date_obj = self.parse_date(value)
        return date_obj.isoformat()

    def open_date_picker(self, target_entry):
        try:
            from tkcalendar import Calendar
        except Exception:
            self.ask_date_manually(target_entry)
            return

        top = tk.Toplevel(self)
        top.title('Sélectionner la date')
        cal = Calendar(top, selectmode='day', date_pattern='yyyy-mm-dd')
        cal.pack(padx=10, pady=10)

        def on_select():
            target_entry.delete(0, 'end')
            target_entry.insert(0, cal.get_date())
            top.destroy()

        btn = tk.Button(top, text='Valider', command=on_select)
        btn.pack(pady=(0, 10))
        top.transient(self.winfo_toplevel())
        top.grab_set()
        top.focus_set()

    def ask_date_manually(self, target_entry):
        date_str = simpledialog.askstring('Date', 'Entrez la date AAAA-MM-JJ', initialvalue=target_entry.get())
        if not date_str:
            return
        try:
            datetime.date.fromisoformat(date_str)
            target_entry.delete(0, 'end')
            target_entry.insert(0, date_str)
        except ValueError:
            messagebox.showerror('Date invalide', 'Format attendu : AAAA-MM-JJ')

    def find_available(self):
        start = self.e_start.get().strip()
        end = self.e_end.get().strip()
        rtype = self.cb_type.get()
        from tkinter import messagebox
        if not start or not end:
            messagebox.showerror('Erreur', 'Veuillez entrer les dates de début et fin')
            return
        try:
            start_iso = self.normalize_date_for_search(start)
            end_iso = self.normalize_date_for_search(end)
            rooms = self.ctrl.available_rooms_by_type(rtype, start_iso, end_iso)
            vals = [r['number'] for r in rooms]
            self.cb_room['values'] = vals
            if vals:
                self.cb_room.current(0)
            else:
                messagebox.showinfo('Aucune chambre', 'Aucune chambre disponible pour ce type et cette période')
        except Exception as e:
            messagebox.showerror('Erreur', str(e))

    def create_reservation(self):
        try:
            first_name = self.e_first_name.get().strip()
            last_name = self.e_last_name.get().strip()
            phone = self.e_phone.get().strip()
            email = self.e_email.get().strip()
            room_number = self.cb_room.get()
            if not room_number:
                from tkinter import messagebox
                messagebox.showerror('Erreur', 'Veuillez sélectionner une chambre disponible')
                return
            if not first_name or not last_name or not phone or not email:
                from tkinter import messagebox
                messagebox.showerror('Erreur', 'Veuillez entrer le nom, prénom, téléphone et email du client')
                return
            # retrouver room_id
            row = self.db.fetchone('SELECT id FROM rooms WHERE number=?', (room_number,))
            if not row:
                from tkinter import messagebox
                messagebox.showerror('Erreur', 'Chambre introuvable')
                return
            room_id = row['id']
            start = self.e_start.get().strip()
            end = self.e_end.get().strip()
            start_iso = self.normalize_date_for_search(start)
            end_iso = self.normalize_date_for_search(end)
            guests = int(self.e_guests.get() or 1)
            client_id = self.ctrl.get_or_create_client(first_name, last_name, phone, email)
            self.ctrl.create_reservation(client_id, room_id, start_iso, end_iso, guests, '')
            from tkinter import messagebox
            messagebox.showinfo('Succès', 'Réservation créée')
            self.refresh_tree()
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror('Erreur', str(e))

    def _get_selected_reservation_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        item = self.tree.item(sel[0])
        return item['values'][0]

    def action_confirm(self):
        rid = self._get_selected_reservation_id()
        if not rid:
            from tkinter import messagebox
            messagebox.showerror('Erreur', 'Sélectionnez une réservation')
            return
        try:
            self.ctrl.confirm_reservation(rid)
            from tkinter import messagebox
            messagebox.showinfo('Succès', 'Réservation confirmée')
            self.refresh_tree()
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror('Erreur', str(e))

    def action_cancel(self):
        rid = self._get_selected_reservation_id()
        if not rid:
            from tkinter import messagebox
            messagebox.showerror('Erreur', 'Sélectionnez une réservation')
            return
        from tkinter import simpledialog, messagebox
        reason = simpledialog.askstring('Annulation', 'Motif d\'annulation (optionnel)')
        try:
            self.ctrl.cancel_reservation(rid, reason or '')
            messagebox.showinfo('Succès', 'Réservation annulée')
            self.refresh_tree()
        except Exception as e:
            messagebox.showerror('Erreur', str(e))

    def action_delete(self):
        rid = self._get_selected_reservation_id()
        if not rid:
            from tkinter import messagebox
            messagebox.showerror('Erreur', 'Sélectionnez une réservation')
            return
        from tkinter import messagebox
        if messagebox.askyesno('Confirmation', 'Supprimer définitivement cette réservation ?'):
            try:
                self.ctrl.delete_reservation(rid)
                messagebox.showinfo('Succès', 'Réservation supprimée')
                self.refresh_tree()
            except Exception as e:
                messagebox.showerror('Erreur', str(e))

    def action_checkin(self):
        rid = self._get_selected_reservation_id()
        if not rid:
            from tkinter import messagebox
            messagebox.showerror('Erreur', 'Sélectionnez une réservation')
            return
        try:
            self.ctrl.check_in(rid)
            from tkinter import messagebox
            messagebox.showinfo('Succès', 'Check-in effectué')
            self.refresh_tree()
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror('Erreur', str(e))

    def action_checkout(self):
        rid = self._get_selected_reservation_id()
        if not rid:
            from tkinter import messagebox
            messagebox.showerror('Erreur', 'Sélectionnez une réservation')
            return
        try:
            self.ctrl.check_out(rid)
            from tkinter import messagebox
            messagebox.showinfo('Succès', 'Check-out effectué')
            self.refresh_tree()
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror('Erreur', str(e))
