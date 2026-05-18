# MONOLITH – Molecular Fragrance Architecture (Django)

**MONOLITH** is a high-precision fragrance e-commerce platform built with Django, featuring industrial-grade design and molecular composition aesthetics.


Quick start
- Requirements: Python 3.10+, pip, venv
- Setup:
  1) python -m venv .venv && .venv\\Scripts\\activate
  2) pip install -r requirements.txt
  3) python manage.py migrate
  4) python manage.py createsuperuser  # follow prompts (optional)
  5) python manage.py loaddata sample_products.json  # load sample data
  6) python manage.py runserver

Open: http://127.0.0.1:8000/
Admin: http://127.0.0.1:8000/admin/

Project notes
- App: shop
- DB: SQLite (db.sqlite3)
- Media: media/ for product images
- Static: static/ (collected to staticfiles/ for production)

Environment variables (optional)
- DEBUG=false for production
- SECRET_KEY (set your own for production)
