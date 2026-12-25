# restaurant-kitchen-service
Creating new dishes and the people who will be responsible for them.
# Restaurant Kitchen Service

A Django web application for managing restaurant dish categories, dishes, and cook assignments.

## Features

- Authentication with protected routes (login required for all pages)
- Home dashboard with live counts (`Dish Types`, `Dishes`, `Cooks`) and session visit counter
- Full CRUD for **Dish Types**, **Dishes**, and **Cooks**
- Search by name (dish types, dishes) and username (cooks) with query-preserving pagination (5 items per page)
- Custom validation for positive dish prices and cook experience range (`0–70` years)
- One-click **Assign me / Delete me** action on dish detail pages
- `(Me)` badge highlighting the currently signed-in cook
- Styled UI built with Bootstrap 5, Bootstrap Icons, `django-crispy-forms`, and `crispy-bootstrap5`

## Tech Stack

- Python 3 / Django
- SQLite (default development database)
- Bootstrap 5 & `crispy-bootstrap5`
- `flake8` for code style checks

## Local Setup

```bash
git clone [https://github.com/sidornazik/restaurant-kitchen-service.git](https://github.com/sidornazik/restaurant-kitchen-service.git)
cd restaurant-kitchen-service
python -m venv .venv