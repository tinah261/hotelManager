# HotelManager — Gestion hôtelière (B&B)

Application desktop en Python pour petits hôtels / B&B (<20 chambres).

Installation

1. Créez et activez un environnement virtuel Python 3.10+ :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Lancer l'application :

```bash
python main.py
```

Fonctionnalités incluses (prototype)

- Architecture MVC minimale
- Base SQLite locale avec données de démonstration chargées au premier lancement
- Interface graphique (CustomTkinter si disponible)
- Modules : Tableau de bord, Réservations (liste + création simple)

Structure du projet

- main.py
- app/
  - app.py (classe App)
  - database.py (gestion SQLite + données de démonstration)
  - models.py
  - controllers/
  - views/

Notes

Ce dépôt est un prototype complet pour démarrer. Les autres modules (facturation, personnel, exports PDF/XLSX, graphiques avancés) sont à compléter et suivent la même architecture.
