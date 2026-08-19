# Requirements Checklist

| Requirement | Status | Implementation |
|---|---|---|
| Login screen | Complete | React login page and `/api/auth/login` |
| Secure password hashing | Complete | Werkzeug password hashing in `backend/models` |
| JWT authentication | Complete | Flask-JWT-Extended and protected routes |
| Employee fields | Complete | Employee model and Workforce form |
| Add employee | Complete | Workforce form and `POST /api/employees` |
| Edit employee | Complete | Workforce form and `PUT /api/employees/<id>` |
| Delete/deactivate employee | Complete | `DELETE` deactivates and preserves history |
| View employee details | Complete | Workforce View action and employee detail modal |
| View employee list | Complete | Paginated Workforce table |
| Search employees | Complete | Server-side name, code, and email search |
| Department filtering | Complete | Server-side department filter and UI control |
| Status filtering | Complete | Server-side Active/Inactive filter and UI control |
| Mark attendance | Complete | Attendance form and `POST /api/attendance` |
| Attendance records | Complete | Date-filtered records table |
| Attendance summary | Complete | `/api/attendance/summary` and analytics table |
| Employee attendance history | Complete | `/api/employees/<id>/attendance` |
| Duplicate attendance prevention | Complete | Unique employee/date constraint and upsert behavior |
| Valid employee reference | Complete | Foreign key and API validation |
| Inactive attendance prevention | Complete | API rejects inactive employees |
| Check-in/check-out validation | Complete | Date/time parsing and chronological check validation |
| Dashboard metrics | Complete | `/api/dashboard/stats` and dashboard cards |
| Department-wise counts | Complete | Backend aggregation and dashboard bars |
| Normalized SQL schema | Complete | `schema.sql` with keys, constraints, and indexes |
| README documentation | Complete | Root `README.md` |
| Setup instructions | Complete | Backend, frontend, database, and environment steps |
| Automated tests | Complete | `backend/tests/test_api.py` |
| Screenshots/demo video | Pending | Capture from the running application before submission |
| Sorting | Complete | Server-side employee and attendance sorting controls |
| CSV export | Complete | Authenticated filtered attendance CSV endpoint and UI download |
| Swagger/OpenAPI | Complete | `docs/openapi.yaml` |
| Docker setup | Complete | Backend/frontend Dockerfiles and MySQL Compose stack |
| Cloud deployment configuration | Complete | `render.yaml`; requires an external MySQL service and deployment account |
| Excel export | Pending | CSV is the implemented spreadsheet-compatible format |
