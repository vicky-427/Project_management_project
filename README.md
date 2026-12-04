# APPZEON — Project & Team Management Platform

Full-stack project and team management platform built for the **APPZEON Junior Full Stack Developer Assessment** with **Next.js (React)**, **FastAPI**, **SQLAlchemy (PostgreSQL / SQLite)**, and **JWT Role-Based Access Control (RBAC)**.

## Prerequisites
- Python 3.10+
- Node.js 18+ & npm
- PostgreSQL 14+ (or SQLite out of the box via `DATABASE_URL`)

## Environment Setup
1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Update `SECRET_KEY` and `DATABASE_URL` if using PostgreSQL (`postgresql://user:pass@localhost:5432/appzeon`).

## Ports
- **Frontend (Next.js):** `http://localhost:3000`
- **Backend API (FastAPI):** `http://localhost:8000`
- **Swagger / OpenAPI Docs:** `http://localhost:8000/docs`

## Run & Stop Instructions
- **Start both services:**
  ```bash
  chmod +x start.sh stop.sh
  ./start.sh
  ```
- **Stop both services cleanly:**
  ```bash
  ./stop.sh
  ```

## Running Automated Backend Tests
```bash
cd backend
source venv/bin/activate
pytest -v
```

## Database Schema & Indexing Rationale
- **`users`**: Indexed on `email` (unique) and `role` for fast login lookup and admin user filtering.
- **`projects`**: Indexed on `manager_id` and `status` so Project Managers and Admins can query assigned/active projects without full table scans.
- **`project_members`**: Composite primary key `(project_id, user_id)` for O(1) membership authorization checks.
- **`tasks`**: Indexed on `project_id`, `assigned_to`, `status`, `priority`, and `due_date` to optimize developer dashboards, status/priority filtering, due-date sorting, and overdue queries (`due_date < now AND status != 'Completed'`).
- **`comments` & `activity_logs`**: Indexed on `task_id` and `created_at` to render chronological task threads and audit trails in a single indexed scan.
