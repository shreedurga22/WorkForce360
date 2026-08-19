# WorkForce360
## Intelligent Workforce Operations Platform

WorkForce360 is a workforce operations platform for managing employee information, attendance operations, and workforce insights through a secure, centralized interface. The application implements the complete functional requirements of the technical assessment while maintaining a modular monolith architecture that is easy to understand, test, and extend.

## Key Capabilities

- JWT-protected administrator login
- Employee creation, editing, viewing, search, pagination, status filtering, sorting, and deactivation
- Attendance marking with duplicate-date protection
- Check-in and check-out tracking with validation
- Attendance records, summary percentages, and employee history
- Workforce dashboard with employee totals, daily attendance, and department distribution
- Authenticated CSV attendance export
- OpenAPI contract for API review
- Docker Compose setup with MySQL
- Responsive React interface with loading, empty, success, and error states

## Technology Stack

- Frontend: React 19, React Router, Axios, Vite
- Backend: Python, Flask, Flask-JWT-Extended, Flask-SQLAlchemy
- Database: MySQL is the primary database for the submitted application; SQLite is supported as an optional zero-setup local development fallback
- Authentication: JWT access tokens and Werkzeug password hashing

## Architecture

The application is a modular monolith. Flask blueprints separate authentication, workforce, attendance, and dashboard APIs. SQLAlchemy models own the relational data design, while the React frontend keeps API access in a shared Axios client and presents each workflow as a page.

This structure provides clear separation without the deployment and operational complexity of microservices at the current scale.

## Database Design

The normalized schema contains `users`, `employees`, and `attendance` tables. Employees and attendance are separate entities connected by a foreign key. Employee code, username, and email are unique. Attendance has a unique `(employee_id, attendance_date)` constraint so one employee cannot have duplicate attendance for a date. Timestamps provide basic record auditing.

The complete MySQL script is [schema.sql](schema.sql).

## API Overview

All employee, attendance, and dashboard endpoints require a JWT bearer token.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Create an administrator for local demo setup |
| POST | `/api/auth/login` | Log in and receive a JWT |
| GET | `/api/employees` | List employees with search, filters, sorting, and pagination |
| POST | `/api/employees` | Create an employee |
| GET | `/api/employees/<id>` | View one employee |
| GET | `/api/employees/<id>/attendance` | View employee attendance history |
| PUT | `/api/employees/<id>` | Update an employee |
| DELETE | `/api/employees/<id>` | Deactivate an employee while preserving history |
| POST | `/api/attendance` | Mark or update attendance |
| POST | `/api/attendance/mark` | Compatibility alias for marking attendance |
| GET | `/api/attendance` | List attendance records with filters and sorting |
| GET | `/api/attendance/export` | Download filtered attendance CSV |
| GET | `/api/attendance/summary` | Get attendance percentages |
| GET | `/api/attendance/employee/<id>/history` | Compatibility history endpoint |
| GET | `/api/dashboard/stats` | Get dashboard statistics |
| GET | `/api/health` | Check API availability |

The complete OpenAPI contract is [docs/openapi.yaml](docs/openapi.yaml).

The compatibility endpoints are retained to preserve the existing frontend/API contract while the canonical routes remain `/api/attendance` and `/api/employees/<id>/attendance`.

## Project Structure

```text
workforce360/
  backend/
    app.py
    config.py
    models/
    routes/
    tests/
    requirements.txt
    Dockerfile
  frontend/
    src/
      api/
      components/
      context/
      pages/
    Dockerfile
    nginx.conf
  docs/openapi.yaml
  schema.sql
  docker-compose.yml
  render.yaml
  README.md
  REQUIREMENTS_CHECKLIST.md
```

## Environment Configuration

Copy `backend/.env.example` to `backend/.env` and set real secrets. Never commit database credentials or JWT secrets.

For MySQL:

```env
SECRET_KEY=replace-with-a-long-random-secret
JWT_SECRET_KEY=replace-with-a-long-random-jwt-secret
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/attendance_db
```

For a quick local demo, SQLite can be enabled as an optional fallback and requires no database server.

## Database Setup

For MySQL, run `schema.sql` in MySQL Workbench or the MySQL CLI to initialize the database schema. Then set `DATABASE_URL` to the MySQL connection string. SQLAlchemy is also configured to create missing tables during application startup for development convenience.

## Backend Setup

```powershell
cd workforce360/backend
python -m pip install -r requirements.txt
python app.py
```

The API runs at `http://localhost:5000`.

## Frontend Setup

```powershell
cd workforce360/frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:5173`.

## Docker Setup

Run the frontend, Flask API, and MySQL together:

```powershell
docker compose up --build
```

The Docker frontend is available at `http://localhost:5173` and the API at `http://localhost:5000`, matching the port mappings in `docker-compose.yml`.

The Compose file contains development placeholder secrets. Replace them before using it outside a local machine.

## Cloud Deployment

[render.yaml](render.yaml) defines a Render Python API service and static frontend service. Set `DATABASE_URL` to an externally managed MySQL-compatible database and update the frontend API URL to the deployed backend before deploying.

## Running the Application

1. Start the backend.
2. Start the frontend.
3. Open `http://localhost:5173`.
4. Create an administrator from the first-time login link, then sign in.
5. Add active employees before marking attendance.

## Testing

Backend tests use Python's built-in `unittest` module and an isolated in-memory SQLite database:

```powershell
cd workforce360/backend
python -m unittest discover -s tests -v
```

The frontend production build can be checked with:

```powershell
cd workforce360/frontend
npm run build
```

## Screenshots

Capture screenshots of the login screen, Workforce Overview, Workforce list, employee details, and Attendance Intelligence views after starting the application. The live UI is the source of truth for the submitted screenshots.

## Design Decisions

- React keeps the workflow UI componentized and easy to enhance during a live task.
- Flask is small, explicit, and appropriate for a modular API at this scale.
- MySQL provides a normalized relational store suitable for employee and attendance relationships.
- Employees and Attendance remain separate entities so historical records are meaningful and queryable.
- Deactivation preserves historical attendance instead of cascading a destructive delete.
- Pagination and server-side filtering/sorting keep list requests bounded as the workforce grows.
- Dashboard metrics are calculated by the backend so the frontend does not invent or inconsistently calculate business statistics.
- A modular monolith keeps responsibilities clear without premature microservice deployment complexity.

## Future Improvements

- Excel export alongside the existing CSV format
- Broader integration and browser tests
- Production migration tooling for schema changes
