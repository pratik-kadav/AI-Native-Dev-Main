# Services Layer (`app/services/`)

This directory represents the **Application Layer** of the application. It acts as the "brain" of the system, isolating business logic, transactional integrity, and data processing from the presentation layer (web routes) and the data storage layer (models).

The architecture follows a strict delegation pattern: routes invoke these services to perform operations, and the services interact with the database via models, raising domain-specific exceptions to trigger standardized error handling.

## Service Breakdown

### Core Business Services

| File | Responsibility |
| :--- | :--- |
| **`booking_service.py`** | **Booking Orchestration**: Handles core booking rules, conflict detection (practitioner/patient overlap), and room allocation logic. It acts as the engine for new appointment creation. |
| **`appointment_service.py`** (`AppointmentStateService`) | **Lifecycle Management & Shared Read Helpers**: Orchestrates appointment state transitions (Confirm, Cancel, Reschedule, Check-in, Complete) and serves as the central repository for shared read-only lookup methods (e.g., practitioner/room directory, appointment lookups). |
| **`patient_service.py`** | **Identity Management**: Centralizes logic for patient lookup and creation, ensuring patient identity consistency across the system. |
| **`dashboard_service.py`** | **Data Aggregation**: Isolates complex queries needed for Practitioner, Receptionist, and Admin dashboards. It separates read-only reporting logic from mutation-heavy state management. |

### Supporting Services

| File | Responsibility |
| :--- | :--- |
| **`audit_service.py`** | **Compliance Logging**: Provides a centralized mechanism to log sensitive actions (appointments created, rooms toggled, cancellations) to the `AuditLog` table, ensuring system traceability. |
| **`auth_service.py`** | **Authentication Logic**: Contains core business rules for user authentication, password handling, and token verification processes. |

---

## Architectural Role

According to our architectural principles:

1.  **Separation of Concerns:** Routes (in `app/routes/`) are thin; they handle HTTP concerns and delegate all heavy lifting to these services.
2.  **Domain Consistency:** Business rules (e.g., "cannot cancel a checked-in appointment") reside here, ensuring that logic is consistent whether invoked via a web form or an API endpoint.
3.  **Transactional Integrity:** Services wrap operations in database transactions (using `begin_nested` or `commit`), ensuring that if a process fails halfway through, the database state remains consistent.
4. **Error Handling:** Services raise `HospitalDomainError` subclasses, which are caught by the global error handler and automatically translated into appropriate HTTP responses (JSON or UI Flash messages).

---

## Mentor Feedback Response (Ticket 2.8.3)

*   **Feedback**: Mentor noted confusion regarding `AppointmentStateService`'s scope, as it contained both lifecycle mutations and read-only helper/lookup methods, contradicting the README's narrow description. Additionally, `BookingService.check_overlap` was identified as unused dead code.
*   **Action**: 
    1. Removed the unused `BookingService.check_overlap` method from `app/services/booking_service.py`.
    2. Updated the `README.md` service description to explicitly document that `AppointmentStateService` serves a dual role: managing appointment lifecycles and providing shared read-only lookup/helper methods.

