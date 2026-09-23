# Hospital Appointment Management System

A robust, AI-assisted hospital appointment scheduling system built with Flask, SQLAlchemy, and PostgreSQL. It supports patient booking, receptionist management, doctor queueing, and administrator auditing.

## Core Features

- **Patient Booking:** Tokenized, stateless appointment booking flow.
- **Staff Workflows:** Role-based access control (RBAC) for Receptionists (check-ins), Doctors (clinical notes), and Admins (system audit).
- **Service Layer Pattern:** Business logic is encapsulated in `app/services/` to ensure consistency and decoupling from HTTP route handlers.
- **Data Integrity:** Pessimistic locking in the service layer prevents double-booking and race conditions.

## Architecture

- **Backend:** Python/Flask.
- **Database:** PostgreSQL via Flask-SQLAlchemy.
- **Frontend:** Server-side rendered templates with static JS enhancements.
- **Security:** Hybrid authentication (Session-based for staff, token-based for patients).

## Getting Started

1. **Prerequisites:** Python 3.10+, PostgreSQL.
2. **Setup:**
   ```bash
   pip install -r requirements.txt
   flask db upgrade
   flask run
   ```

## Project Structure

- `app/`: Core application logic, including services, models, and route handlers.
- `templates/`: HTML templates for server-side rendering, categorized by user role (admin, auth, patient, staff).
- `static/`: Frontend assets (JS, CSS) for the application.
- `adr/`: Architectural Decision Records documenting key design and AI-native development choices.
- `verifications/`: Audit reports, security assessments, and production readiness reviews.
- `specs/`: Original requirements and functional specifications for features.
- `tests/`: Automated test suite for validating core journeys and concurrency.
- `migrations/`: Database schema migration scripts.

