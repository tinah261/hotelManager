# -*- coding: utf-8 -*-
"""
Fonctions utilitaires réutilisables
"""
from datetime import datetime


def parse_date(s):
    return datetime.fromisoformat(s)
