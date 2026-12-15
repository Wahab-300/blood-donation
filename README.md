# Blood Donation Database

A Django web application for managing blood donor records.

## Features

- Add, view, edit and delete donors (CRUD)
- Search by name or cell number
- Filter by blood group
- Pagination
- Login-protected pages
- Validation: Pakistani cell format, unique numbers, disease details required when disease is selected
- Responsive Bootstrap interface
- Automated tests

## Donor Fields

ID, Name, Cell, Blood Group, Donation Day, Donation Time, Any Disease (+ details)

## Tech Stack

Python 3.13, Django 6.1, SQLite, Bootstrap 5

## Setup

```bash
git clone <repo-url> && cd blood_donation
python3 -m venv webproject
source webproject/bin/activate
pip install -r requirements.txt
```

Create a `.env` file:

```
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

Then:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Run Tests

```bash
python manage.py test
```

## Project Structure

- `config/` project settings and root URLs
- `donors/` the app: models, views, forms, templates, static files, tests
