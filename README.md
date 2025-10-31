# RentalHub+ — Equipment Rental Management System

A production-ready Django web application for managing equipment rentals, featuring REST APIs, authentication, async tasks, and comprehensive admin features.

## Features

- **Custom User Model** with role-based access (admin/customer)
- **Equipment Management** with categories, availability tracking, and images
- **Booking System** with overlap prevention, auto-cost calculation, and discounts
- **REST API** with JWT authentication, throttling, and pagination
- **Email Notifications** for registration, booking approvals, and reminders
- **Celery Tasks** for auto-cancellation and scheduled reminders
- **Admin Panel** with reports, charts, and bulk actions
- **Audit Logging** for tracking all model changes
- **Redis Caching** for improved performance
- **Docker Deployment** ready with PostgreSQL and Redis

## Tech Stack

- Django 5.2.7
- PostgreSQL (via Docker)
- Redis (via Docker)
- Celery (async tasks)
- Django REST Framework (API)
- JWT Authentication
- Bootstrap 5 (UI)
- Chart.js (Admin Reports)
- Docker & Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Python 3.12+ (for local development)

### Setup

1. **Clone the repository**
   ```bash
   cd rentalhub
   ```

2. **Create `.env` file** (copy from `env.example` and customize)
   ```bash
   cp env.example .env
   ```

3. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

4. **Run migrations** (if not auto-run)
   ```bash
   docker-compose run --rm web python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   docker-compose run --rm web python manage.py createsuperuser
   ```

6. **Access the application**
   - Web: http://localhost:8000
   - Admin: http://localhost:8000/admin/
   - API: http://localhost:8000/api/

## Project Structure

```
rentalhub/
├── rentalhub/          # Project settings
│   ├── settings.py    # Django settings with env vars
│   ├── urls.py        # Root URL config
│   └── celery.py      # Celery configuration
├── rentals/           # Main app
│   ├── models.py      # CustomUser, Equipment, Booking, Payment, AuditLog
│   ├── admin.py       # Admin customization with inlines and actions
│   ├── views.py       # Frontend views with caching
│   ├── signals.py     # Equipment availability & audit logging
│   ├── middleware.py  # Request logging middleware
│   ├── tasks.py       # Celery async tasks
│   ├── api/           # REST API
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── permissions.py
│   └── tests.py       # Test suite
├── templates/         # Bootstrap templates
├── docker-compose.yml # Services: web, db, redis, worker, beat
├── Dockerfile         # Production-ready image
└── requirements.txt   # Python dependencies
```

## API Endpoints

### Public Endpoints
- `POST /api/register/` - User registration
- `POST /api/login/` - JWT login
- `GET /api/equipment/` - List equipment (filtered, paginated, cached)

### Authenticated Endpoints
- `POST /api/bookings/` - Create booking
- `GET /api/bookings/my/` - List own bookings
- `PATCH /api/bookings/{id}/approve/` - Approve booking (admin)
- `GET /api/reports/summary/` - Admin reports data

## Business Rules

- **Overlap Prevention**: Cannot book equipment with overlapping dates
- **Auto-Cost Calculation**: Computes total based on days with 10% discount for >7 days
- **Equipment Availability**: Auto-updated when booking status changes
- **Auto-Cancel**: Pending bookings cancelled after 24 hours (Celery)
- **Email Reminders**: Sent 1 day before booking end date (Celery)

## Testing

Run tests:
```bash
docker-compose run --rm web python manage.py test
```

Tests cover:
- Booking overlap prevention
- Equipment availability signals
- API authentication and endpoints

## CI/CD

GitHub Actions workflow (`.github/workflows/ci.yml`) runs tests on push/PR with PostgreSQL and Redis services.

## Deployment

The project is configured for deployment with:
- `Dockerfile` for containerization
- `docker-compose.yml` for multi-service orchestration
- `whitenoise` for static file serving
- `gunicorn` as WSGI server
- Environment-based configuration via `.env`

## Environment Variables

Key variables (see `env.example`):
- `SECRET_KEY` - Django secret key
- `DATABASE_URL` - PostgreSQL connection
- `REDIS_URL` - Redis connection
- `DEBUG` - Debug mode (True/False)
- `EMAIL_BACKEND` - Email backend configuration

## License

MIT

