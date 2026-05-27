# -*- coding: utf-8 -*-
"""
Controller pour gérer les réservations: CRUD et détection de conflits
"""
from datetime import datetime


class ReservationController:
    def __init__(self, db):
        self.db = db

    def list_reservations(self):
        rows = self.db.fetchall('''
            SELECT r.*, c.first_name, c.last_name, rm.number as room_number
            FROM reservations r
            LEFT JOIN clients c ON r.client_id=c.id
            LEFT JOIN rooms rm ON r.room_id=rm.id
            ORDER BY r.start_date
        ''')
        return rows

    def can_book(self, room_id, start_date, end_date, exclude_reservation_id=None):
        # détecte conflit simple: dates chevauchantes (end_date non inclus)
        q = 'SELECT * FROM reservations WHERE room_id=? AND status NOT IN ("Annulée") AND NOT (end_date<=? OR start_date>=?)'
        params = (room_id, start_date, end_date)
        rows = self.db.fetchall(q, params)
        if exclude_reservation_id:
            rows = [r for r in rows if r['id'] != exclude_reservation_id]
        return len(rows) == 0

    def available_rooms_by_type(self, room_type, start_date, end_date):
        # retourne les rooms de type room_type disponibles sur la période
        if room_type == 'Autre':
            rooms = self.db.fetchall('SELECT * FROM rooms WHERE type NOT IN ("Simple","Double","Suite") AND status NOT IN ("Hors service","En nettoyage")')
        else:
            rooms = self.db.fetchall('SELECT * FROM rooms WHERE type=? AND status NOT IN ("Hors service","En nettoyage")', (room_type,))
        available = []
        for r in rooms:
            if self.can_book(r['id'], start_date, end_date):
                available.append(r)
        return available

    def get_client_by_contact(self, phone, email):
        return self.db.fetchone('SELECT * FROM clients WHERE phone=? OR email=?', (phone, email))

    def create_client(self, first_name, last_name, phone, email, nationality='Madagascar', id_document=''):
        return self.db.execute('''INSERT INTO clients (first_name,last_name,phone,email,nationality,id_document)
            VALUES (?,?,?,?,?,?)''', (first_name, last_name, phone, email, nationality, id_document))

    def get_or_create_client(self, first_name, last_name, phone, email):
        if not first_name or not last_name or not phone or not email:
            raise ValueError('Nom, prénom, téléphone et email sont requis pour le client')
        client = self.get_client_by_contact(phone, email)
        if client:
            return client['id']
        return self.create_client(first_name, last_name, phone, email)

    def create_reservation(self, client_id, room_id, start_date, end_date, guests=1, notes=''):
        room = self.db.fetchone('SELECT price, capacity FROM rooms WHERE id=?', (room_id,))
        if not room:
            raise ValueError('Chambre introuvable')
        if guests > room['capacity']:
            raise ValueError(f"Le nombre de personnes ne peut pas dépasser la capacité de la chambre ({room['capacity']}).")
        if not self.can_book(room_id, start_date, end_date):
            raise ValueError('Conflit de réservation pour la chambre et les dates fournies')
        # calculer total basique
        nights = (datetime.fromisoformat(end_date) - datetime.fromisoformat(start_date)).days
        nights = max(1, nights)
        total = nights * (room['price'] if room else 0)
        rid = self.db.execute('''INSERT INTO reservations (client_id,room_id,start_date,end_date,guests,status,notes,total,paid)
            VALUES (?,?,?,?,?,?,?,0,0)''', (client_id, room_id, start_date, end_date, guests, 'Confirmée', notes))
        # mettre total séparément
        self.db.execute('UPDATE reservations SET total=? WHERE id=?', (total, rid))
        return rid

    def confirm_reservation(self, reservation_id):
        return self.db.execute('UPDATE reservations SET status=? WHERE id=?', ('Confirmée', reservation_id))

    def cancel_reservation(self, reservation_id, reason=''):
        # conserver la réservation mais marquer annulée
        current = self.db.fetchone('SELECT notes FROM reservations WHERE id=?', (reservation_id,))
        notes = current['notes'] if current and current['notes'] else ''
        if reason:
            notes = f"{notes}\nAnnulation: {reason}" if notes else f"Annulation: {reason}"
        return self.db.execute('UPDATE reservations SET status=?, notes=? WHERE id=?', ('Annulée', notes, reservation_id))

    def delete_reservation(self, reservation_id):
        return self.db.execute('DELETE FROM reservations WHERE id=?', (reservation_id,))

    def check_in(self, reservation_id):
        # set status occupied and room status
        res = self.db.fetchone('SELECT room_id FROM reservations WHERE id=?', (reservation_id,))
        if not res:
            raise ValueError('Réservation introuvable')
        room_id = res['room_id']
        self.db.execute('UPDATE reservations SET status=? WHERE id=?', ('Occupée', reservation_id))
        self.db.execute('UPDATE rooms SET status=? WHERE id=?', ('Occupée', room_id))
        return True

    def check_out(self, reservation_id):
        res = self.db.fetchone('SELECT room_id FROM reservations WHERE id=?', (reservation_id,))
        if not res:
            raise ValueError('Réservation introuvable')
        room_id = res['room_id']
        self.db.execute('UPDATE reservations SET status=? WHERE id=?', ('Terminé', reservation_id))
        self.db.execute('UPDATE rooms SET status=? WHERE id=?', ('Libre', room_id))
        return True
