# -*- coding: utf-8 -*-
"""
Gestion de la base de données SQLite et chargement des données initiales
"""
import sqlite3
import os
from pathlib import Path
import datetime


class Database:
    def __init__(self, path='data/hotel.db'):
        self.path = Path(path)
        # Supprime la base existante pour repartir proprement (conformément à la demande)
        if self.path.exists():
            try:
                self.path.unlink()
            except Exception:
                pass
        self.conn = sqlite3.connect(str(self.path))
        self.conn.row_factory = sqlite3.Row
        self._ensure_schema()
        # charger données de démonstration avec prix en Ariary
        self._load_demo_data()

    def _ensure_schema(self):
        cur = self.conn.cursor()
        # chambres
        cur.execute('''
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            number TEXT UNIQUE,
            type TEXT,
            capacity INTEGER,
            price REAL,
            status TEXT
        )
        ''')

        # clients
        cur.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT,
            last_name TEXT,
            phone TEXT,
            email TEXT,
            nationality TEXT,
            id_document TEXT,
            vip INTEGER DEFAULT 0,
            blocked INTEGER DEFAULT 0
        )
        ''')

        # réservations
        cur.execute('''
        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            room_id INTEGER,
            start_date TEXT,
            end_date TEXT,
            guests INTEGER,
            status TEXT,
            notes TEXT,
            total REAL DEFAULT 0,
            paid INTEGER DEFAULT 0,
            FOREIGN KEY(client_id) REFERENCES clients(id),
            FOREIGN KEY(room_id) REFERENCES rooms(id)
        )
        ''')

        # paiements
        cur.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reservation_id INTEGER,
            amount REAL,
            method TEXT,
            date TEXT,
            note TEXT,
            FOREIGN KEY(reservation_id) REFERENCES reservations(id)
        )
        ''')

        # employés (simple)
        cur.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT,
            last_name TEXT,
            role TEXT,
            phone TEXT,
            salary REAL,
            hired_date TEXT
        )
        ''')

        self.conn.commit()

    def _load_demo_data(self):
        cur = self.conn.cursor()
        # ajouter 5 chambres
        # Créer 5 chambres avec numéros auto-formattés C001..C005 et prix en Ariary
        rooms = [
            ('C001', 'Simple', 1, 200000.0, 'Libre'),
            ('C002', 'Double', 2, 350000.0, 'Libre'),
            ('C003', 'Suite', 4, 900000.0, 'Libre'),
            ('C004', 'Double', 2, 400000.0, 'Hors service'),
            ('C005', 'Simple', 1, 220000.0, 'En nettoyage')
        ]
        cur.executemany('INSERT INTO rooms (number, type, capacity, price, status) VALUES (?,?,?,?,?)', rooms)

        # clients
        clients = [
            ('Alice', 'Durand', '+261345678901', 'alice@example.com', 'Madagascar', 'ID12345', 0, 0),
            ('Bob', 'Martin', '+261698765432', 'bob@example.com', 'Madagascar', 'ID67890', 1, 0),
            ('Carlos', 'Lopez', '+261234567890', 'carlos@example.com', 'Espagne', 'ID24680', 0, 0)
        ]
        cur.executemany('''INSERT INTO clients (first_name,last_name,phone,email,nationality,id_document,vip,blocked)
                        VALUES (?,?,?,?,?,?,?,?)''', clients)

        # deux réservations exemples (dates relatives)
        cur.execute('SELECT id FROM rooms WHERE number=?', ('C001',))
        r1 = cur.fetchone()['id']
        cur.execute('SELECT id FROM rooms WHERE number=?', ('C002',))
        r2 = cur.fetchone()['id']
        cur.execute('SELECT id FROM clients WHERE first_name=?', ('Alice',))
        c1 = cur.fetchone()['id']
        cur.execute('SELECT id FROM clients WHERE first_name=?', ('Bob',))
        c2 = cur.fetchone()['id']

        today = datetime.date.today()
        res = [
            (c1, r1, str(today), str(today + datetime.timedelta(days=2)), 1, 'Confirmée', 'Arrivée tardive', 2*200000.0, 0),
            (c2, r2, str(today + datetime.timedelta(days=3)), str(today + datetime.timedelta(days=5)), 2, 'Confirmée', '', 2*350000.0, 0)
        ]
        cur.executemany('''INSERT INTO reservations
            (client_id,room_id,start_date,end_date,guests,status,notes,total,paid)
            VALUES (?,?,?,?,?,?,?,?,?)''', res)

        self.conn.commit()

    # méthodes utilitaires
    def fetchone(self, query, params=()):
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchone()

    def fetchall(self, query, params=()):
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchall()

    def execute(self, query, params=()):
        cur = self.conn.cursor()
        cur.execute(query, params)
        self.conn.commit()
        return cur.lastrowid
