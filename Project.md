# 🧩 Django Developer Project  
**Project Title:** RentalHub+ — Equipment Rental Management System  

---

## 🎯 Objective  
Build a production-ready Django web app for renting equipment.  
The project must demonstrate solid understanding of Django ORM, REST API, authentication, middleware, Celery, signals, caching, and deployment setup.

---

## 🧱 Project Requirements  

### 1. Setup & Configuration  
- Project name: `rentalhub`, app name: `rentals`
- Use **PostgreSQL** and **Docker Compose** (`web`, `db`, `redis`)
- Configure `.env` and `.env.example` for secrets and DB credentials
- Integrate **Celery + Redis** for async tasks
- Add `whitenoise`, `gunicorn`, and `dj-database-url`
- Implement caching using **Redis** for API and template views

---

### 2. Models  
**CustomUser (extends AbstractUser)**  
- Fields: `phone`, `address`, `role` (`admin`, `customer`), `profile_image`

**Category**  
- Fields: `name`, `description`, `slug`

**Equipment**  
- Fields: `name`, `category`, `description`, `rental_price_per_day`, `is_available`, `image`
- Method: `mark_unavailable()`

**Booking**  
- Fields: `user`, `equipment`, `start_date`, `end_date`, `total_cost`, `status` (`pending`, `approved`, `returned`, `cancelled`)
- Auto-calculate `total_cost` on save

**Payment**  
- Fields: `booking`, `amount`, `method`, `timestamp`, `is_successful`

**AuditLog**  
- Fields: `user`, `action`, `object_type`, `object_id`, `timestamp`, `changes` (JSON)

---

### 3. Signals  
- When booking is approved → mark equipment unavailable  
- When booking returned/cancelled → mark available  
- On any model save/delete → create entry in `AuditLog`

---

### 4. Custom Middleware  
- `RequestLoggingMiddleware` to log request method, path, user, and response time  

---

### 5. Templates (Frontend)  
- Use **Bootstrap 5**  
- Pages:
  - Home
  - Equipment list (filter + pagination + search)
  - Equipment detail
  - My bookings
  - Profile page
  - Admin dashboard  
- Use `base.html` for template inheritance

---

### 6. REST API (DRF)  
Endpoints under `/api/`:

| Endpoint | Method | Access | Description |
|-----------|---------|---------|-------------|
| `/api/register/` | POST | Public | Create new user |
| `/api/login/` | POST | Public | JWT login |
| `/api/equipment/` | GET | Public | List & filter equipment (cached) |
| `/api/bookings/` | POST | Authenticated | Create booking |
| `/api/bookings/my/` | GET | Authenticated | View own bookings |
| `/api/bookings/{id}/approve/` | PATCH | Admin | Approve booking |
| `/api/reports/summary/` | GET | Admin | Monthly report data |

Requirements:
- **JWT Authentication** (`djangorestframework-simplejwt`)
- Custom **permission class** (e.g., `IsAdminOrOwner`)
- Apply **view throttling** for anonymous users
- Use DRF **serializers** and **pagination**

---

### 7. Admin Panel  
- Inline Bookings in Equipment  
- Filters: category, status, availability  
- Custom admin action: bulk mark available/unavailable  
- Read-only `AuditLog` entries  

---

### 8. Business Rules  
- Prevent overlapping bookings for same equipment  
- Auto-cancel pending bookings after 24h (Celery task)  
- Apply discount for rentals > 7 days  
- Cache home & list pages for 5 minutes  

---

### 9. Notifications  
- Send emails for:
  - Registration confirmation  
  - Booking approval  
  - Reminder 1 day before booking end (Celery periodic task)  
- Use Django’s console email backend for development

---

### 10. Reports  
- `/admin/reports/` page with charts using Chart.js  
  - Total revenue per month  
  - Top 5 rented equipment  
  - Booking count by category  

---

### 11. Tests  
Write tests for:
- Booking overlap prevention  
- Equipment availability logic  
- API endpoints (authentication + booking)  
Use `pytest` or Django’s `TestCase`

---

### 12. CI & Deployment  
- Add `.github/workflows/ci.yml` to run tests  
- Include:
  - `Dockerfile`
  - `docker-compose.yml`
  - `requirements.txt`
- Must run using:
  ```bash
  docker-compose up --build
