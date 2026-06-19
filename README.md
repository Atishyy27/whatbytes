# Healthcare Backend System

## 1. Project Overview
A robust, production-ready Django REST Framework backend for a healthcare application. The system allows users to securely register, login, and manage patients, doctors, and patient-doctor mappings. It is designed with performance, security, and scalability in mind.

## 2. Architecture
- **Framework**: Django & Django REST Framework
- **Database**: PostgreSQL 15
- **Authentication**: JWT (JSON Web Tokens) with SimpleJWT
- **Server**: Gunicorn (WSGI) behind Nginx (Reverse Proxy)
- **Containerization**: Docker & Docker Compose
- **Observability**: Prometheus & Grafana for metrics monitoring

## 3. API Documentation
The system provides the following RESTful endpoints:

### Authentication
- `POST /api/auth/register/`: Register a new user (requires `email` and `password`).
- `POST /api/auth/login/`: Authenticate and receive access/refresh JWT tokens.
- `POST /api/auth/refresh/`: Refresh an expired access token.

### Patients
- `GET /api/patients/`: List all patients owned by the current user.
- `POST /api/patients/`: Create a new patient.
- `GET /api/patients/<id>/`: Retrieve a specific patient.
- `PUT /api/patients/<id>/`: Update a specific patient.
- `DELETE /api/patients/<id>/`: Delete a specific patient.

### Doctors
- `GET /api/doctors/`: List all doctors.
- `POST /api/doctors/`: Create a new doctor.
- `GET /api/doctors/<id>/`: Retrieve a specific doctor.
- `PUT /api/doctors/<id>/`: Update a specific doctor.
- `DELETE /api/doctors/<id>/`: Delete a specific doctor.

### Mappings
- `GET /api/mappings/`: List all patient-doctor mappings.
- `GET /api/mappings/?patient=<id>`: Filter mappings by a specific patient.
- `POST /api/mappings/`: Create a new patient-doctor mapping.
- `DELETE /api/mappings/<id>/`: Delete a specific mapping.

## 4. Authentication Flow
The API uses strict JWT-based authentication:
1. **Register**: Send `email` and `password` to `/api/auth/register/`. The password must contain at least 8 characters, a number, and a special character.
2. **Login**: Authenticate with `email` and `password` at `/api/auth/login/` to receive a token pair (`access` and `refresh`).
3. **Authorized Requests**: Include the access token in the header of subsequent requests: `Authorization: Bearer <access_token>`.

## 5. Docker Setup
The entire application stack is fully containerized using Docker Compose.

**To run the application:**
```bash
docker-compose up -d --build
```
This will spin up four containers:
- **db**: PostgreSQL database
- **web**: Gunicorn running the Django application (exposed internally on 8000)
- **nginx**: Nginx reverse proxy (exposed externally on 8080)
- **prometheus**: Prometheus metrics server (exposed on 9090)
- **grafana**: Grafana dashboards (exposed on 3000)

## 6. PostgreSQL Setup
The default SQLite database has been completely replaced with PostgreSQL for robust production usage. 
The database is initialized automatically by Docker Compose. You can apply the migrations using:
```bash
docker-compose exec web python manage.py migrate
```

## 7. Load Testing Results
A benchmark was run against the `/api/auth/login/` endpoint with **50 concurrent Virtual Users (VUs)** for a duration of 15 seconds.

**Metrics Captured:**
- **Median (p50) Latency**: 1.86s
- **p90 Latency**: 4.48s
- **p95 Latency**: 4.60s
- **Max Latency**: 4.80s
- **Throughput**: ~13.13 requests/second
- **Error Rate**: 0.00% (0 out of 268 requests failed)

## 8. Performance Investigation
The performance investigation highlighted that hashing algorithms directly impact latency. While Argon2 and PBKDF2 provide significant security, they are highly CPU intensive. PBKDF2 was chosen as a balanced password hasher for this environment, and through experimentation, 8 Gunicorn workers was identified as the sweet spot to maximize concurrency and handle the heavy CPU load of the login endpoint. Moving to asynchronous views or offloading authentication to a dedicated microservice could further improve throughput.

## 9. Verification Summary

### Authentication
- ✓ Register
- ✓ Login
- ✓ JWT Validation

### Patients
- ✓ Create
- ✓ Read
- ✓ Update
- ✓ Delete

### Doctors
- ✓ Create
- ✓ Read
- ✓ Update
- ✓ Delete

### Mappings
- ✓ Create
- ✓ Read
- ✓ Delete

### Security
- ✓ Unauthorized Access Rejected
- ✓ Validation Errors Returned

## 10. Future Improvements
- Implement caching (Redis/Memcached) for read-heavy endpoints like `/api/doctors/`.
- Introduce asynchronous background task workers (Celery) for heavy data processing.
- Add comprehensive unit testing for all endpoints and CI/CD pipelines.
- Implement rate limiting to prevent abuse on public endpoints.
