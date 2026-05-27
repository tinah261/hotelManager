# -*- coding: utf-8 -*-
"""
Modèles utilitaires légers pour accès aux données
"""
from dataclasses import dataclass


@dataclass
class Room:
    id: int
    number: str
    type: str
    capacity: int
    price: float
    status: str


@dataclass
class Client:
    id: int
    first_name: str
    last_name: str
    phone: str
    email: str


@dataclass
class Reservation:
    id: int
    client_id: int
    room_id: int
    start_date: str
    end_date: str
    guests: int
    status: str
    total: float
