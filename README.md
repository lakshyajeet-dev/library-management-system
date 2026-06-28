# Library Management System API

A RESTful API for managing a library's books, members, and borrowing workflow — built with Django REST Framework, JWT authentication, and role-based authorization.

## Features

- **JWT Authentication** — register, login, refresh tokens, role embedded in token claims
- **Role-Based Authorization** — Admin / Librarian / Member roles with different permissions
- **Multi-copy Book Inventory** — each `Book` can have multiple physical `BookCopy` records, each independently tracked (available, borrowed, lost, etc.)
- **Borrowing System** — checkout, return, automatic overdue fine calculation, per-member borrowing limits
- **Reservation / Waitlist System** — members can reserve a book with no available copies; when a copy is returned, the next person in the queue is automatically promoted
- **Searchable, filterable book catalog**
- **Interactive API docs** via Swagger/ReDoc

## Tech Stack

- Python 3.14, Django 6, Django REST Framework
- djangorestframework-simplejwt (JWT auth)
- django-filter (search/filtering)
- drf-yasg (Swagger/ReDoc API docs)
- SQLite (development database)
- Postman (manual + automated endpoint testing)

## Project Structure

config/          # Project settings, root URLs, Swagger config

accounts/        # Custom User model, auth endpoints (register/login/profile)

books/           # Author, Category, Book, BookCopy models + API

transactions/    # Borrow, Reservation models + API (checkout/return/waitlist logic)

## Setup

```bash
git clone <your-repo-url>
cd library-management-system
python -m venv venv
venv\Scripts\Activate        # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit:
- API docs: `http://127.0.0.1:8000/api/docs/`
- Admin panel: `http://127.0.0.1:8000/admin/`

## Key Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register/` | Register a new member |
| POST | `/api/v1/auth/login/` | Get JWT access + refresh tokens |
| POST | `/api/v1/auth/login/refresh/` | Refresh an access token |
| GET | `/api/v1/users/me/` | View own profile |
| GET | `/api/v1/books/` | List/search/filter books |
| POST | `/api/v1/books/` | Add a book (librarian/admin only) |
| POST | `/api/v1/borrows/checkout/` | Borrow a book |
| POST | `/api/v1/borrows/return/` | Return a borrowed book |
| GET | `/api/v1/borrows/my_borrows/` | View own borrow history |
| POST | `/api/v1/reservations/reserve/` | Reserve a book with no available copies |
| GET | `/api/v1/reservations/my_reservations/` | View own reservations |