# -*- coding: utf-8 -*-
"""
Controller pour la gestion des chambres (CRUD minimal)
"""


class RoomController:
    def __init__(self, db):
        self.db = db

    def list_rooms(self):
        return self.db.fetchall('SELECT * FROM rooms ORDER BY number')

    def _next_room_number(self):
        # trouve le plus grand numéro existant au format C### et incrémente
        rows = self.db.fetchall("SELECT number FROM rooms WHERE number LIKE 'C%' ORDER BY number DESC LIMIT 1")
        if not rows:
            return 'C001'
        last = rows[0]['number']
        try:
            n = int(last[1:])
            return f"C{(n+1):03d}"
        except Exception:
            return 'C001'

    def add_room(self, number, type_, capacity, price, status='Libre'):
        # si number vide -> générer
        if not number:
            number = self._next_room_number()
        return self.db.execute('''INSERT INTO rooms (number, type, capacity, price, status)
            VALUES (?,?,?,?,?)''', (number, type_, capacity, price, status))

    def update_room_status(self, room_id, status):
        return self.db.execute('UPDATE rooms SET status=? WHERE id=?', (status, room_id))

    def delete_room(self, room_id):
        return self.db.execute('DELETE FROM rooms WHERE id=?', (room_id,))
