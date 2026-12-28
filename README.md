# Restaurant Kitchen Service

A Django web application for managing restaurant dish categories, dishes, and cook assignments.

## Features

- Authentication with protected routes (login required for all pages)
- Role-aware account management: only a cook themselves or staff (`is_staff`) can update or delete a cook account
- Home dashboard with live counts (`Dish Types`, `Dishes`, `Cooks`) and session visit counter
- Full CRUD for **Dish Types**, **Dishes**, and **Cooks**
- Search by name (dish types, dishes) and username (cooks) with query-preserving pagination (5 items per page)
- Model-level validation for positive dish prices (`>= 0.01`) and cook experience (`0–70` years)
- One-click **Assign me / Delete me** action on dish detail pages
- `(Me)` badge highlighting the currently signed-in cook
- Styled UI built with Bootstrap 5, Bootstrap Icons, `django-crispy-forms`, and `crispy-bootstrap5`

## Tech Stack

- Python 3 / Django
- SQLite (default development database)
- Bootstrap 5 & `crispy-bootstrap5`
- `python-dotenv` for environment variables
- `flake8` for code style checks

## Local Setup

1. Clone the repository and enter the project directory:

```bash
git clone https://github.com/sidornazik/restaurant-kitchen-service.git
cd restaurant-kitchen-service
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
```

- **Windows (CMD):** `.venv\Scripts\activate`
- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **macOS / Linux:** `source .venv/bin/activate`

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure environment variables:

Copy `.env.sample` to `.env` and replace the placeholder secret key:

```bash
cp .env.sample .env
```

*(On Windows CMD: `copy .env.sample .env`)*

You can generate a secret key with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

5. Apply migrations, create a superuser, and start the server:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Running Tests & Linter

```bash
python manage.py test
flake8 kitchen kitchen_service
```
## Live Demo

- URL: https://restaurant-kitchen-service-jzrp.onrender.com/.onrender.com
- Demo login: `user`
- Demo password: `user12345`
