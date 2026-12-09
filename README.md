# UrbanPulse – Smart City Intelligence & Civic Management Platform

**Empowering Cities. Connecting Communities.**

UrbanPulse is a full-stack smart-city management platform connecting citizens, field officers, department supervisors, department administrators, and city administrators. It provides a public-facing **Citizen Portal** and a **Municipal Operations Console** backed by FastAPI, SQLAlchemy 2.x, PostgreSQL, and React + TypeScript.

## Core Modules
- **Citizen Management & Portal:** Registration, profile, address/zone management, complaint submission, tracking, and feedback.
- **Smart Complaint Management:** 7-stage complaint lifecycle (`Submitted` → `Under Review` → `Assigned` → `In Progress` → `Resolved` → `Verified` → `Closed`, plus `Rejected` and `Reopened`).
- **Waste Management:** Collection schedules, vehicles, zone analytics, and missed collection resolution.
- **Water Management:** Leakage reporting, pipeline tracking, service zones, and maintenance scheduling.
- **Road Infrastructure:** Pothole & damage tracking, inspections, and repair workflows.
- **Departments & Field Operations:** 6 municipal departments, officer management, task scheduling, and inspection evidence.
- **Geographical City Intelligence:** Self-contained interactive SVG city map with zone boundaries, priority markers, and clustering (zero paid map APIs).
- **Analytics & Reporting:** Real-time PostgreSQL KPIs, Recharts visualizations, and CSV/PDF report exports.
- **Notifications & Administration:** In-app notifications, global search, RBAC management, and immutable audit logs.

## Tech Stack
- **Frontend:** React, TypeScript, Vite, Tailwind CSS, shadcn/ui patterns, Lucide Icons, Recharts, React Router, TanStack Query, React Hook Form, Zod
- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2.x, Pydantic v2, Alembic, JWT, bcrypt
- **Database:** PostgreSQL 18 (local)
- **Testing:** Pytest, Vitest, React Testing Library, Playwright

## Local Setup (Windows PowerShell)
See `docs/GITHUB_ROADMAP.md` for the 102-PR engineering roadmap and `CONTRIBUTING.md` for workflow guidelines.
