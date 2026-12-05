# Clinic System

![Clinic-System live site](https://github.com/user-attachments/assets/e234bfe2-7548-4719-9ffa-afe38645292f)

**Live demo:** https://clinic-system-h669.onrender.com

A clinic management web app built with Django and Django REST Framework. Patients can book appointments with doctors, and services, doctor schedules and price offers are managed through a REST API and an admin panel.

## Features
- Patient accounts linked to Django users
- Services with durations
- Doctor schedules and appointment booking with slot checking
- Price negotiation and offers on services
- REST API (Django REST Framework)
- Django admin for managing everything

## Tech Stack
- Python, Django, Django REST Framework
- HTML, CSS, JavaScript
- SQLite

## Run Locally (Windows CMD)
```
git clone https://github.com/mohammedhany01/Clinic-System.git
cd Clinic-System
python -m venv .venv
.venv\Scripts\activate
python -m pip install django djangorestframework
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000

## Author
Mohammed Hany - Full-stack developer from Egypt
