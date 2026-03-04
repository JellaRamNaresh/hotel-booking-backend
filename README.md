# Hotel Booking Backend API

## 1. Project Title
**Hotel Booking Backend API**

## 2. Overview
Hotel Booking Backend API is a Django REST Framework service for managing hotels, rooms, and room bookings.  
It provides secure JWT-based authentication, booking conflict checks, pagination, throttling, and Redis-backed caching for improved API performance.

## 3. Features
- Custom user model support
- JWT authentication (`/api/token/`, `/api/token/refresh/`)
- CRUD APIs for hotels, rooms, and bookings
- Booking overlap prevention with transactional safety
- Date validation for booking requests
- Pagination for list endpoints
- User rate throttling
- Redis caching for hotel listing responses
- Admin panel for managing all core models

## 4. Tech Stack
- Python
- Django
- Django REST Framework
- JWT Authentication (`djangorestframework-simplejwt`)
- Redis caching (`django-redis`)
- Docker containerization
- Gunicorn production server

## 5. Installation
### Prerequisites
- Python 3.10+
- pip
- Redis (for cache functionality)

### Local Setup
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

API base URL (default): `http://127.0.0.1:8000/`

## 6. Running with Docker
```bash
docker compose up --build
```

This starts:
- `web` service (Django + Gunicorn) on `http://localhost:8000`
- `redis` service on `localhost:6379`

## 7. API Endpoints
- `GET /api/hotels/`
- `GET /api/rooms/`
- `GET /api/bookings/`
- `POST /api/token/`
- `POST /api/token/refresh/`

Notes:
- Most API endpoints require JWT authentication.
- Obtain an access token via `/api/token/`, then send:
  `Authorization: Bearer <access_token>`
