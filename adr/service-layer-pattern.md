# ADR 0001: Service Layer Pattern, Error Handling Segregation, and Configuration Management

## Status
Accepted

## Context
Initial project iterations relied on iterative, AI-assisted development, resulting in significant architectural fragmentation:
1. **Logic Fragmentation:** Business logic was duplicated across HTTP route handlers. Audit findings (B2.4.1) identified this as a "Rank 2" maintainability risk.
2. **Error Fragmentation:** Error handling was mixed within route handlers(using `flash`, `abort`, `jsonify`), preventing global error handling.
3. **Configuration/Theme Fragmentation:** Implementation of features like the theme toggle was hindered by hardcoded values in templates and unwired configuration files (the "B2.7.1 Velocity Trap"), making UI/UX changes brittle.

## Decisions

### 1. Centralized Service Layer
We implemented a centralized Service Layer pattern (`app/services/`). All state-transitioning business logic (e.g., booking, rescheduling, status updates) must be channeled through these services. 

### 2. Error Handling Segregation
We segregated error handling into `app/exceptions.py` (domain exceptions) and `app/errors.py` (centralized API handlers).

### 3. Centralized Configuration Management
To address the "B2.7.1 Velocity Trap," we extracted theme and application settings into `app/config.py`. We refactored templates to reference these centralized configuration variables rather than relying on hardcoded values.

## Consequences
- **Positive:** Centralized business logic, easier unit testing, consistent validation, improved maintainability. Eliminated logic divergence. Standardized API error contract. Centralized UI configuration allowing for scalable theme/settings management.
- **Negative:** Increased boilerplate code in route handlers; requires disciplined adherence to only use service methods for state changes.
