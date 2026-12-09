# UrbanPulse Architecture & Windows Local Setup

## Overview
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, TanStack Query, React Router, Recharts, Zod, React Hook Form.
- **Backend:** FastAPI, SQLAlchemy 2.x, Pydantic v2, Alembic, PyJWT, bcrypt, ReportLab.
- **Database:** Local PostgreSQL 18 (`urbanpulse`).

## API Prefixes (`/api/v1`)
- `/auth` — Register, login, refresh, logout, `/me`
- `/users` — Citizen profile, address, notification preferences, activity summary
- `/departments` — 6 municipal departments & SLA metrics
- `/complaints` — Categories, CRUD, pagination/filtering/sorting, attachments, assignment, 7-stage state machine, citizen feedback
- `/waste` — Vehicles, collection schedules, missed pickups, area stats
- `/water` — Leakage & pipeline issues, maintenance scheduling, stats
- `/roads` — Potholes, road damage, inspections, stats
- `/officers` — Field officer roster & active task workload
- `/tasks` — Task assignment, scheduling, inspection reports
- `/locations` — Self-contained SVG city zones & multi-layer map markers
- `/analytics` — Live PostgreSQL KPIs, category/department/priority aggregations
- `/reports` — JSON report preview & CSV/PDF exports
- `/notifications` — In-app notifications & municipal announcements
- `/admin` — User/role management & immutable audit logs
