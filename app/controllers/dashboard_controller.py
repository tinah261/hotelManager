# -*- coding: utf-8 -*-
"""
Logique métier pour le tableau de bord
"""
from datetime import date, datetime, timedelta


class DashboardController:
    def __init__(self, db):
        self.db = db

    def room_status_counts(self):
        rows = self.db.fetchall('SELECT status, COUNT(*) as cnt FROM rooms GROUP BY status')
        return {r['status']: r['cnt'] for r in rows}

    def todays_arrivals_departures(self):
        today = date.today().isoformat()
        arrivals = self.db.fetchall('SELECT * FROM reservations WHERE start_date=?', (today,))
        departures = self.db.fetchall('SELECT * FROM reservations WHERE end_date=?', (today,))
        return arrivals, departures

    def revenue(self, days=1):
        # revenu pour période: days jours (1=jour,7=semaine,30=moi)
        end = date.today()
        start = end - timedelta(days=days-1)
        rows = self.db.fetchall('SELECT SUM(total) as s FROM reservations WHERE start_date BETWEEN ? AND ?', (start.isoformat(), end.isoformat()))
        val = rows[0]['s'] if rows and rows[0]['s'] is not None else 0
        return val

    def occupancy_rate(self):
        total = self.db.fetchone('SELECT COUNT(*) as c FROM rooms')[0]
        occupied = self.db.fetchone("SELECT COUNT(DISTINCT room_id) FROM reservations WHERE status IN ('Confirmée','Occupée')")[0]
        try:
            rate = round((occupied / total) * 100, 1) if total else 0
        except Exception:
            rate = 0
        return rate
