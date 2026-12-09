# Changelog

## [1.0.0] - 2026-12-09
### Added
- **Phase 1–2:** Modular FastAPI + React/Vite/TS architecture, lavender-white UI design system, reusable `DataTable`, `Modal`, `Toast`, `CitizenLayout`, and `MunicipalLayout`.
- **Phase 3:** JWT authentication, bcrypt hashing, and 5-role RBAC (`citizen`, `field_officer`, `department_supervisor`, `department_admin`, `city_admin`).
- **Phase 4–5:** Citizen Portal (dashboard, profile, preferences, submission wizard, tracking timeline, feedback) and Municipal Complaints Triage with strict lifecycle state machine.
- **Phase 6–8:** Waste Management, Water Management, and Road Infrastructure modules with database-backed stats.
- **Phase 9–10:** Department Management, Field Operations & Inspection Reports, and self-contained SVG Geographical City Intelligence map.
- **Phase 11–12:** Live PostgreSQL Analytics, CSV & ReportLab PDF exports, Notifications, Announcements, and Admin Audit Logs.
- **Phase 13–14:** Idempotent demonstration data seeder (`backend/app/scripts/seed.py`), security headers & rate-limiting middleware, and Windows PowerShell launcher (`scripts/dev.ps1`).
