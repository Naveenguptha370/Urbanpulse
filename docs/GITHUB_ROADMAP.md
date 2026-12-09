# UrbanPulse – GitHub Contribution Roadmap (102 PRs & 108 Commits)

**Project:** UrbanPulse – Smart City Intelligence & Civic Management Platform  
**Targets:** Exactly **102 Pull Requests** | Minimum **105 Commits** (108 planned)  
**Workflow:** Feature branches (`feature/*`, `fix/*`, `test/*`, `docs/*`, `perf/*`, `chore/*`) → Local checks & tests → PR → Review → Merge to `main`.

---

## Phase Summary

| Phase | Title | PR Range | PR Count | Planned Commits |
| :--- | :--- | :--- | :---: | :---: |
| Phase 1 | Architecture and Project Setup | PR #001 – #007 | 7 | 8 |
| Phase 2 | Design System and Frontend Application Shell | PR #008 – #015 | 8 | 9 |
| Phase 3 | Authentication and Role Management | PR #016 – #022 | 7 | 8 |
| Phase 4 | Citizen Management (Module A) | PR #023 – #027 | 5 | 5 |
| Phase 5 | Smart Complaint Management (Module B) | PR #028 – #037 | 10 | 11 |
| Phase 6 | Waste Management (Module C) | PR #038 – #044 | 7 | 7 |
| Phase 7 | Water Management (Module D) | PR #045 – #050 | 6 | 6 |
| Phase 8 | Road Infrastructure (Module E) | PR #051 – #056 | 6 | 6 |
| Phase 9 | Departments and Field Operations (Modules F & G) | PR #057 – #066 | 10 | 11 |
| Phase 10 | Geographical City Intelligence (Module H) | PR #067 – #073 | 7 | 7 |
| Phase 11 | Analytics and Reporting (Module I) | PR #074 – #081 | 8 | 8 |
| Phase 12 | Notifications and Administration (Modules J & K) | PR #082 – #090 | 9 | 9 |
| Phase 13 | Testing, Security, and Realistic Seeding | PR #091 – #097 | 7 | 7 |
| Phase 14 | Documentation and Production Preparation | PR #098 – #102 | 5 | 6 |
| **Total** | **All 14 Phases** | **PR #001 – #102** | **102** | **108** |

---

## Detailed 102-PR Roadmap

### Phase 1: Architecture and Project Setup (PR #001 – #007)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #001** | Initialize project root and community files | `chore/repo-init` | Add `.gitignore`, `LICENSE`, `README.md`, `CONTRIBUTING.md`, `.env.example`. | Root files exist, no secrets committed, clean `git status`. |
| **PR #002** | Add GitHub contribution roadmap and trackers | `docs/github-roadmap` | Create `docs/GITHUB_ROADMAP.md`, `PR_TRACKER.md`, `COMMIT_TRACKER.md`, `DEVELOPMENT_LOG.md`. | Exactly 102 PRs and 108 commits documented and tracked. |
| **PR #003** | Scaffold FastAPI backend structure and health API | `feature/backend-scaffold` | Create `backend/app/` modular layout, `requirements.txt`, Pydantic settings, `/api/v1/health`. | FastAPI server starts locally and `/api/v1/health` returns 200 OK. |
| **PR #004** | Configure SQLAlchemy 2.x and Alembic migrations | `feature/database-alembic` | Set up SQLAlchemy engine/session, `Base` model with timestamps/soft-delete mixins, and Alembic `env.py`. | `alembic current` connects to local PostgreSQL without errors. |
| **PR #005** | Scaffold React + TypeScript + Vite frontend | `feature/frontend-scaffold` | Initialize `frontend/` with Vite, React 18+, TypeScript, Tailwind CSS, and `@/` path aliases. | `npm run build` succeeds and Vite dev server renders root app. |
| **PR #006** | Configure linters and test runners | `chore/tooling-qa` | Set up Ruff/Pytest for backend and ESLint/Prettier/Vitest for frontend. | `pytest` and `vitest run` execute cleanly with sample smoke tests. |
| **PR #007** | Add DB verification and seed CLI skeleton | `chore/db-cli-skeleton` | Add `backend/app/scripts/verify_db.py` and `seed.py` entrypoint skeleton. | `python -m app.scripts.verify_db` verifies PostgreSQL connectivity. |

### Phase 2: Design System and Frontend Application Shell (PR #008 – #015)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #008** | Implement lavender-white design tokens and typography | `style/design-tokens` | Configure Inter font, CSS variables, Tailwind palette (soft lavender-white, pure white, refined purple). | Design tokens documented and applied globally in `index.css`. |
| **PR #009** | Build core UI primitives | `feature/ui-primitives` | Implement Button, Badge, Card, Input, Select, Textarea, Label following shadcn/ui patterns. | All variants accessible, keyboard-navigable, and unit tested. |
| **PR #010** | Build overlay, feedback, and state primitives | `feature/ui-feedback` | Implement Modal, ConfirmationDialog, Toast, Skeleton, EmptyState, ErrorState. | Modals trap focus; states render cleanly across breakpoints. |
| **PR #011** | Build reusable DataTable with sort and pagination | `feature/ui-datatable` | Create generic typed `DataTable` with column sorting, pagination bar, and filter slot. | Renders empty/loading/data states cleanly with unit tests. |
| **PR #012** | Build Municipal Admin Application Shell | `feature/admin-shell` | Implement responsive Sidebar (12 nav items), TopNav (search, notifications, profile, role badge, breadcrumbs, quick actions). | Collapsible sidebar on desktop, drawer on mobile/tablet. |
| **PR #013** | Build Public Citizen Portal Shell | `feature/citizen-shell` | Create public-facing Citizen Portal header, navigation, announcements banner, and footer. | Distinct citizen UX separate from municipal admin dashboard. |
| **PR #014** | Configure React Router and role-aware routes | `feature/router-setup` | Set up lazy-loaded routes for Citizen Portal and Municipal Console. | All sidebar & portal routes resolve without 404s. |
| **PR #015** | Configure TanStack Query and API client | `feature/api-client` | Set up Axios/Fetch wrapper with auth header injection, token refresh hook, and QueryClient. | Failed requests surface structured API errors to Toast/ErrorState. |

### Phase 3: Authentication and Role Management (PR #016 – #022)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #016** | Create auth and RBAC database models | `feature/auth-models` | Create `users`, `roles`, `permissions`, `user_roles` tables and initial Alembic migration. | Migration applies cleanly to PostgreSQL with FK constraints. |
| **PR #017** | Implement bcrypt hashing and JWT security utils | `feature/jwt-security` | Add password hashing, access/refresh JWT creation & verification, and `get_current_user`. | Expired/invalid tokens return 401; passwords never stored plain. |
| **PR #018** | Implement `/api/v1/auth` endpoints | `feature/auth-api` | Build register, login, refresh, logout, and `/me` endpoints with Pydantic schemas. | Full auth flow works via OpenAPI `/docs` and Pytest. |
| **PR #019** | Implement 5-role RBAC permission middleware | `feature/rbac-guards` | Enforce Citizen, Field Officer, Dept Supervisor, Dept Admin, City Admin permissions. | Unauthorized role requests return 403 Forbidden. |
| **PR #020** | Build Frontend Auth pages and AuthContext | `feature/auth-ui` | Build Login, Citizen Registration, and session persistence with React Hook Form + Zod. | Users can register, sign in, and stay signed in across reloads. |
| **PR #021** | Build ProtectedRoute and role-based nav filtering | `feature/role-ui-guards` | Hide unauthorized sidebar items and redirect unauthorized route access. | Each of the 5 roles sees only permitted views and actions. |
| **PR #022** | Add Auth & RBAC backend and frontend tests | `test/auth-rbac` | Write Pytest auth/RBAC tests and Vitest login/guard tests. | All auth & RBAC tests pass without mocks bypassing logic. |

### Phase 4: Citizen Management – Module A (PR #023 – #027)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #023** | Create `citizen_profiles` model and migration | `feature/citizen-model` | Add `citizen_profiles` table (address, ward/zone, notification prefs) and migration. | Linked 1:1 with `users` table with referential integrity. |
| **PR #024** | Implement Citizen profile and preferences API | `feature/citizen-api` | Build `/api/v1/users/me/profile` GET/PATCH and notification preferences endpoints. | Validation rejects malformed phone/postal/address fields. |
| **PR #025** | Implement Citizen activity and complaint summary API | `feature/citizen-activity-api` | Endpoint returning citizen's complaint counts, recent updates, and activity log. | Returns real aggregated counts from PostgreSQL. |
| **PR #026** | Build Citizen Portal Dashboard & Profile pages | `feature/citizen-portal-ui` | Build Citizen Home, My Profile, Address Management, and Notification Preferences UI. | Citizen can edit address/preferences and persist to DB. |
| **PR #027** | Add Citizen Management unit and integration tests | `test/citizen-module` | Pytest API tests + RTL profile form validation tests. | All tests pass. |

### Phase 5: Smart Complaint Management – Module B (PR #028 – #037)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #028** | Create Complaint module database models | `feature/complaint-models` | Create `complaint_categories`, `complaints`, `complaint_attachments`, `complaint_status_history`, `complaint_assignments`, `feedback` + migration. | All foreign keys, unique complaint code, and indexes created. |
| **PR #029** | Implement Complaint lifecycle state machine | `feature/complaint-state-machine` | Enforce Submitted → Under Review → Assigned → In Progress → Resolved → Verified → Closed (+ Rejected/Reopened with reason). | Invalid transitions raise 400/422 with clear messages. |
| **PR #030** | Implement `/api/v1/complaints` CRUD & search API | `feature/complaints-api` | Build create, list (paginated/filtered/sorted), detail, and soft-delete endpoints. | Citizens see own; supervisors/admins see department/city scope. |
| **PR #031** | Implement Complaint image attachment upload API | `feature/complaint-uploads` | Secure local upload with MIME type & file size validation and retrieval endpoint. | Rejects disallowed file types or oversized files (>5MB). |
| **PR #032** | Implement assignment, status update & feedback APIs | `feature/complaint-workflow-api` | Endpoints for assigning to officer/dept, updating status with history log, and citizen rating/feedback. | Every status change writes an immutable `complaint_status_history` row. |
| **PR #033** | Build Citizen Complaint Submission wizard | `feature/complaint-submit-ui` | Multi-field form (category, priority, location, description, image upload) with Zod validation. | Submitting creates real DB record and shows unique tracking ID. |
| **PR #034** | Build Citizen Complaint Tracking & Detail page | `feature/complaint-detail-ui` | Show status timeline, attachments, officer notes, reopen option, and citizen feedback form. | Real-time status history and feedback submission work end-to-end. |
| **PR #035** | Build Municipal Complaints Triage table | `feature/complaints-admin-ui` | Filterable DataTable by status, priority, category, zone, and search query. | Pagination, sorting, and quick-view drawer work smoothly. |
| **PR #036** | Build Assignment & Status Transition modals | `feature/complaint-actions-ui` | Modals for supervisors to assign officers and officers/admins to transition status with notes/reason. | State machine rules reflected in available actions. |
| **PR #037** | Add Complaint lifecycle & validation tests | `test/complaints-module` | Pytest state machine, upload validation, RBAC scope tests + RTL form tests. | Full complaint suite passes. |

### Phase 6: Waste Management – Module C (PR #038 – #044)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #038** | Create Waste Management models and migration | `feature/waste-models` | Create `waste_vehicles` and `waste_collections` tables with zone links. | Migration applies cleanly. |
| **PR #039** | Implement `/api/v1/waste` CRUD & schedule APIs | `feature/waste-api` | Endpoints for collection schedules, vehicle records, collection status updates, and missed collection reports. | Full CRUD + filtering by zone, date, and waste category. |
| **PR #040** | Implement Waste statistics and area analytics API | `feature/waste-analytics-api` | Aggregate collection efficiency, missed pickups, and tonnage/volume by zone. | Computed directly from PostgreSQL `waste_collections`. |
| **PR #041** | Build Waste Management Overview & Schedule page | `feature/waste-schedule-ui` | KPI cards, area-wise Recharts chart, and collection schedule table. | All charts and tables backed by `/api/v1/waste`. |
| **PR #042** | Build Waste Vehicles & Zone Assignment UI | `feature/waste-vehicles-ui` | Vehicle registry table, add/edit vehicle modal, and zone assignment. | Vehicle status updates persist to DB. |
| **PR #043** | Build Missed Collection reporting & resolution UI | `feature/waste-missed-ui` | Form/modal to log missed collections and dispatch/resolve them. | Missed collection status updates reflected in analytics. |
| **PR #044** | Add Waste Management backend and frontend tests | `test/waste-module` | Pytest + Vitest tests for schedules, vehicles, and analytics. | All tests pass. |

### Phase 7: Water Management – Module D (PR #045 – #050)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #045** | Create `water_issues` model and migration | `feature/water-model` | Table for leakage reports, pipeline issues, supply complaints, service zones, and maintenance dates. | Migration applies cleanly. |
| **PR #046** | Implement `/api/v1/water` endpoints | `feature/water-api` | CRUD, filtering by zone/severity/type, maintenance scheduling, and repair assignment. | Proper validation and RBAC checks. |
| **PR #047** | Implement Water issue analytics service | `feature/water-analytics-api` | Aggregate active leaks, pipeline repairs, average response time, and zone breakdown. | Derived from `water_issues` table. |
| **PR #048** | Build Water Management Dashboard & Issue table | `feature/water-ui` | KPI cards, zone issue breakdown chart, and filterable water issues table. | Real data displayed with loading/empty/error states. |
| **PR #049** | Build Water Maintenance Scheduling & Repair UI | `feature/water-maintenance-ui` | Modals for reporting water issues, scheduling maintenance, and assigning repair crews. | All mutations invalidate queries and update UI. |
| **PR #050** | Add Water Management backend and frontend tests | `test/water-module` | Pytest + Vitest tests for water endpoints and UI. | All tests pass. |

### Phase 8: Road Infrastructure – Module E (PR #051 – #056)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #051** | Create `road_issues` model and migration | `feature/road-model` | Table for road damage, potholes, severity, inspection status, and maintenance requests. | Migration applies cleanly. |
| **PR #052** | Implement `/api/v1/roads` endpoints | `feature/road-api` | CRUD, pothole tracking, inspection logging, and repair assignment endpoints. | Proper validation and RBAC checks. |
| **PR #053** | Implement Road condition analytics service | `feature/road-analytics-api` | Aggregate road condition index by zone, open potholes, and repair completion rate. | Derived from `road_issues` table. |
| **PR #054** | Build Road Infrastructure Dashboard & Pothole Tracker | `feature/roads-ui` | KPIs, condition chart, and filterable road issues table. | Responsive layout across desktop/tablet/mobile. |
| **PR #055** | Build Road Inspection & Maintenance Request UI | `feature/roads-inspection-ui` | Modals for logging inspections, creating maintenance requests, and updating repair status. | Updates persist and reflect in road analytics. |
| **PR #056** | Add Road Infrastructure backend and frontend tests | `test/roads-module` | Pytest + Vitest tests for road endpoints and UI. | All tests pass. |

### Phase 9: Departments and Field Operations – Modules F & G (PR #057 – #066)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #057** | Create Department & Field Operations models | `feature/dept-ops-models` | Create `departments`, `officers`, `field_tasks`, `inspection_reports` tables + migration. | Links to users, complaints, and zones. |
| **PR #058** | Implement `/api/v1/departments` API | `feature/departments-api` | CRUD for 6 core departments, personnel listing, work allocation, and SLA metrics. | Department-scoped permissions enforced. |
| **PR #059** | Implement `/api/v1/officers` and `/api/v1/tasks` APIs | `feature/field-ops-api` | Officer management, task assignment, scheduling, completion tracking, and workload stats. | Prevents double-booking or invalid status transitions. |
| **PR #060** | Implement Inspection Reports & evidence upload API | `feature/inspection-reports-api` | Endpoints to submit field inspection reports with photo evidence validation. | Reports immutable after submission; linked to `field_tasks`. |
| **PR #061** | Build Department Directory & Detail pages | `feature/departments-ui` | Cards/table for 6 departments, personnel roster, and department KPIs. | Department Admins can manage personnel. |
| **PR #062** | Build Department Supervisor SLA & Allocation view | `feature/supervisor-ui` | Work allocation board and SLA performance charts per department. | Real-time department metrics displayed. |
| **PR #063** | Build Field Operations Task Board & Workload UI | `feature/field-ops-ui` | Task assignment board, officer workload chart, and schedule calendar/list. | Supervisors can assign and reschedule tasks. |
| **PR #064** | Build Field Officer Task Execution & Report UI | `feature/officer-tasks-ui` | Officer's assigned tasks view, progress updates, and inspection report submission form. | Officers can complete tasks and upload evidence. |
| **PR #065** | Build Inspection Evidence Viewer & History modal | `feature/inspection-viewer-ui` | Modal displaying inspection findings, timestamps, and uploaded evidence photos. | Clean image preview and metadata display. |
| **PR #066** | Add Departments & Field Operations tests | `test/dept-field-ops` | Pytest + Vitest tests for departments, officers, tasks, and inspection reports. | All tests pass. |

### Phase 10: Geographical City Intelligence – Module H (PR #067 – #073)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #067** | Create `city_zones` and `locations` models | `feature/geo-models` | Tables for city zones (polygon/coordinates metadata) and locations + migration. | Indexed lat/lng and zone_id columns. |
| **PR #068** | Implement `/api/v1/locations` geo-query API | `feature/locations-api` | Endpoints for zones, map markers across complaints/waste/water/roads, and clustering. | Supports layer, priority, and zone filtering. |
| **PR #069** | Build self-contained Interactive City Map component | `feature/city-map-engine` | Custom SVG/Canvas interactive city map with zoom/pan, zone polygons, and no paid APIs. | Smooth pan/zoom and crisp rendering in lavender/white theme. |
| **PR #070** | Implement priority markers, layers & clustering | `feature/map-markers-layers` | Color-coded priority pins, toggleable layers (Complaints, Waste, Water, Roads), and cluster badges. | Clicking cluster zooms/expands; clicking pin opens detail card. |
| **PR #071** | Build City Map filter panel & Map/List switcher | `feature/city-map-ui` | Filter sidebar, zone stats summary, and toggle between Map View and List View. | Filters sync with URL/query state. |
| **PR #072** | Integrate interactive Location Picker into forms | `feature/location-picker` | Click-on-map or zone+address picker inside Complaint, Water, and Road submission forms. | Selected coordinates & zone populate form fields cleanly. |
| **PR #073** | Add Geographical City Intelligence tests | `test/city-map` | Pytest geo-filter tests + Vitest map filter/layer toggle tests. | All tests pass. |

### Phase 11: Analytics and Reporting – Module I (PR #074 – #081)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #074** | Implement `/api/v1/analytics` core KPIs & trends API | `feature/analytics-kpi-api` | SQL aggregations for total/resolved/pending complaints, avg resolution time, dept comparison. | 100% derived from PostgreSQL; no hardcoded values. |
| **PR #075** | Implement `/api/v1/analytics` breakdown endpoints | `feature/analytics-breakdown-api` | Monthly trends, category distribution, area-wise issues, priority analysis, and resolution efficiency. | Supports date-range, department, and zone filters. |
| **PR #076** | Implement `/api/v1/reports` generator endpoints | `feature/reports-api` | Daily, Weekly, Monthly, Department, and Complaint summary report builders. | Structured JSON report payloads with metadata. |
| **PR #077** | Implement CSV and PDF report export endpoints | `feature/report-exports` | Streaming CSV export and local PDF generation (e.g., ReportLab/WeasyPrint-free pure Python or ReportLab). | Downloaded CSV/PDF files open cleanly with real DB data. |
| **PR #078** | Build Main Municipal Overview Dashboard | `feature/overview-dashboard` | Welcome banner, KPI cards, interactive Recharts, recent complaints, dept performance, priority list, map preview. | All widgets connected to live API queries. |
| **PR #079** | Build Advanced Analytics page | `feature/analytics-ui` | Multi-chart analytics workspace with date-range, zone, and department filters. | Charts resize responsively and handle empty ranges. |
| **PR #080** | Build Reports Center page | `feature/reports-ui` | Report type selector, preview table, and one-click CSV / PDF export buttons. | Exports trigger real file downloads. |
| **PR #081** | Add Analytics & Reporting accuracy and export tests | `test/analytics-reports` | Pytest aggregation accuracy & CSV/PDF content tests + Vitest dashboard tests. | All tests pass. |

### Phase 12: Notifications and Administration – Modules J & K (PR #082 – #090)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #082** | Create `notifications`, `announcements`, `audit_logs` models | `feature/notif-admin-models` | Database tables + Alembic migration for notifications, announcements, and immutable audit logs. | Indexed by user_id, read status, and timestamp. |
| **PR #083** | Implement `/api/v1/notifications` API | `feature/notifications-api` | List notifications, unread count, mark single/all as read, and announcement endpoints. | Users only access their own notifications. |
| **PR #084** | Wire automatic notification triggers into workflows | `feature/notification-triggers` | Emit notifications on complaint status change, task assignment, and maintenance reminders. | Triggered reliably in service layer. |
| **PR #085** | Implement `/api/v1/admin` management & audit APIs | `feature/admin-api` | User/role management, department/category config, system settings, and audit log query endpoints. | Restricted to City Admin (and scoped Dept Admin where applicable). |
| **PR #086** | Build Notification Center & Announcements UI | `feature/notifications-ui` | TopNav bell popover + dedicated Notifications & Announcements page. | Mark-as-read updates unread badge immediately. |
| **PR #087** | Build Global Search bar and results modal | `feature/global-search` | TopNav search querying complaints, zones, departments, and officers. | Keyboard shortcut (`Ctrl+K`) and instant navigation work. |
| **PR #088** | Build Admin User, Role & Category Management UI | `feature/admin-users-ui` | Tabs for managing users, assigning roles, configuring departments and complaint categories. | Changes persist and write audit log entries. |
| **PR #089** | Build Audit Logs viewer & System Settings UI | `feature/admin-audit-ui` | Filterable audit log table, system settings form, and clearly-labeled Demo Data status panel. | Audit logs record actor, action, entity, and timestamp. |
| **PR #090** | Add Notifications & Administration tests | `test/notif-admin` | Pytest RBAC/audit tests + Vitest UI tests. | All tests pass. |

### Phase 13: Testing, Security, and Realistic Seeding (PR #091 – #097)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #091** | Build comprehensive PostgreSQL demo data seeder | `feature/demo-seeder` | `backend/app/scripts/seed.py` seeding 6 depts, 5 role accounts, citizens, zones, complaints, waste/water/road issues, tasks, notifications. | Idempotent seeding command; all demo records clearly labeled. |
| **PR #092** | Harden API security, rate limiting & upload checks | `fix/security-hardening` | Add rate-limiting middleware, CORS tightening, security headers, and upload path traversal prevention. | Security tests verify rate limits and header presence. |
| **PR #093** | Expand backend Pytest integration suite | `test/backend-integration` | Full API integration tests across all 14 `/api/v1/*` prefixes and role boundaries. | High pass rate and zero unhandled 500s. |
| **PR #094** | Expand frontend Vitest + RTL component suite | `test/frontend-unit` | Unit and integration tests for forms, tables, charts, and role guards. | `vitest run` passes cleanly. |
| **PR #095** | Configure Playwright E2E test infrastructure | `test/playwright-setup` | Set up `playwright.config.ts`, auth fixtures, and CI-ready local test runner. | Sample E2E smoke test passes against local stack. |
| **PR #096** | Add Playwright E2E user journey tests | `test/playwright-e2e` | E2E tests for Citizen complaint submission, Supervisor assignment, Field Officer resolution, and Admin audit logs. | Critical paths verified end-to-end in real browser. |
| **PR #097** | Perform responsive UI & accessibility polish | `style/responsive-a11y` | Fix mobile/tablet overflow, focus rings, contrast, and empty/error state consistency. | Clean layout at 375px, 768px, and 1440px. |

### Phase 14: Documentation and Production Preparation (PR #098 – #102)

| PR # | Title | Branch | Objective & Scope | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **PR #098** | Write Architecture, ERD & API documentation | `docs/architecture-api` | Add `docs/ARCHITECTURE.md`, `docs/DATABASE_SCHEMA.md`, and API usage examples. | Accurate to implemented models and routes. |
| **PR #099** | Add Windows PowerShell setup & run scripts | `chore/windows-scripts` | Add `scripts/setup.ps1`, `scripts/seed.ps1`, `scripts/dev.ps1` for one-command local launch. | Tested on Windows PowerShell 5.1. |
| **PR #100** | Optimize bundle splitting and SQL indexes | `perf/optimization` | Route-level code splitting in Vite and composite PostgreSQL indexes for analytics queries. | Improved bundle chunk sizes and query plans. |
| **PR #101** | Add production build & health check verification | `chore/prod-readiness` | Verify `npm run build`, FastAPI production startup, and env var validation. | Clean production build with zero TS/build errors. |
| **PR #102** | Final v1.0.0 release audit and changelog | `docs/release-v1` | Create `CHANGELOG.md`, update `README.md` and trackers to 102/102 PRs. | All 102 PRs and 105+ commits verified. |

---

## Minimum 105-Commit Roadmap (108 Planned Commits)

| Commit # | PR # | Conventional Commit Message |
| :---: | :---: | :--- |
| C001 | PR #001 | `chore: initialize repository with license, gitignore, env example, and contributing guide` |
| C002 | PR #001 | `docs: write root README with project overview and local setup instructions` |
| C003 | PR #002 | `docs: add 102-PR and 108-commit GitHub roadmap, trackers, and development log` |
| C004 | PR #003 | `feat(backend): scaffold FastAPI application structure, config, and health endpoint` |
| C005 | PR #004 | `feat(db): configure SQLAlchemy 2.x engine, base mixins, and Alembic migrations` |
| C006 | PR #005 | `feat(frontend): scaffold React TypeScript Vite app with Tailwind CSS` |
| C007 | PR #006 | `chore(qa): configure Ruff, Pytest, ESLint, Prettier, and Vitest` |
| C008 | PR #007 | `chore(db): add PostgreSQL connectivity check and seed CLI skeleton` |
| C009 | PR #008 | `style(ui): define lavender-white design tokens, Inter typography, and Tailwind theme` |
| C010 | PR #009 | `feat(ui): build core form and surface primitives (Button, Card, Badge, Input, Select)` |
| C011 | PR #010 | `feat(ui): build Modal, ConfirmationDialog, Toast, Skeleton, EmptyState, and ErrorState` |
| C012 | PR #011 | `feat(ui): implement typed DataTable with sorting, pagination, and filter toolbar` |
| C013 | PR #012 | `feat(layout): build responsive Municipal Admin shell with sidebar, topnav, and breadcrumbs` |
| C014 | PR #013 | `feat(layout): build public-facing Citizen Portal shell and navigation` |
| C015 | PR #014 | `feat(router): configure lazy-loaded routes for Citizen Portal and Municipal Console` |
| C016 | PR #015 | `feat(api): configure TanStack Query client and Axios API wrapper with error handling` |
| C017 | PR #015 | `test(ui): add smoke tests for design system primitives and shells` |
| C018 | PR #016 | `feat(db): add users, roles, permissions, and user_roles models and migration` |
| C019 | PR #017 | `feat(auth): implement bcrypt password hashing and JWT access/refresh token utilities` |
| C020 | PR #018 | `feat(auth): implement /api/v1/auth register, login, refresh, logout, and me endpoints` |
| C021 | PR #019 | `feat(rbac): implement 5-role permission dependencies and authorization guards` |
| C022 | PR #020 | `feat(auth-ui): build login, citizen registration, and AuthContext session persistence` |
| C023 | PR #021 | `feat(auth-ui): add ProtectedRoute and role-filtered navigation` |
| C024 | PR #022 | `test(auth): add Pytest auth/RBAC integration tests` |
| C025 | PR #022 | `test(auth-ui): add Vitest tests for login validation and route guards` |
| C026 | PR #023 | `feat(citizen): add citizen_profiles model and Alembic migration` |
| C027 | PR #024 | `feat(citizen): implement citizen profile, address, and notification preference APIs` |
| C028 | PR #025 | `feat(citizen): implement citizen activity history and complaint summary endpoint` |
| C029 | PR #026 | `feat(citizen-ui): build Citizen Portal dashboard, profile, and address management pages` |
| C030 | PR #027 | `test(citizen): add backend and frontend tests for citizen management` |
| C031 | PR #028 | `feat(complaints): create complaint, category, attachment, history, assignment, and feedback models` |
| C032 | PR #029 | `feat(complaints): implement strict complaint lifecycle state machine service` |
| C033 | PR #030 | `feat(complaints): implement /api/v1/complaints CRUD, pagination, and filtering endpoints` |
| C034 | PR #031 | `feat(complaints): add secure local file upload and validation for complaint attachments` |
| C035 | PR #032 | `feat(complaints): implement assignment, status transition, and citizen feedback endpoints` |
| C036 | PR #033 | `feat(complaints-ui): build Citizen Complaint Submission wizard with Zod validation` |
| C037 | PR #034 | `feat(complaints-ui): build Citizen Complaint Tracking, timeline, and feedback view` |
| C038 | PR #035 | `feat(complaints-ui): build Municipal Complaints triage DataTable and filter bar` |
| C039 | PR #036 | `feat(complaints-ui): build Assignment and Status Transition modals` |
| C040 | PR #037 | `test(complaints): add Pytest state machine, upload, and RBAC scope tests` |
| C041 | PR #037 | `test(complaints-ui): add RTL tests for complaint submission and tracking views` |
| C042 | PR #038 | `feat(waste): create waste_vehicles and waste_collections models and migration` |
| C043 | PR #039 | `feat(waste): implement /api/v1/waste schedules, vehicles, and missed collection endpoints` |
| C044 | PR #040 | `feat(waste): implement database-backed waste collection statistics and area analytics` |
| C045 | PR #041 | `feat(waste-ui): build Waste Management overview dashboard and schedule table` |
| C046 | PR #042 | `feat(waste-ui): build Waste Vehicles registry and zone assignment modals` |
| C047 | PR #043 | `feat(waste-ui): build Missed Collection reporting and resolution workflow` |
| C048 | PR #044 | `test(waste): add Pytest and Vitest coverage for waste management module` |
| C049 | PR #045 | `feat(water): create water_issues model and Alembic migration` |
| C050 | PR #046 | `feat(water): implement /api/v1/water leakage, pipeline, and maintenance endpoints` |
| C051 | PR #047 | `feat(water): implement water issue analytics and repair assignment service` |
| C052 | PR #048 | `feat(water-ui): build Water Management dashboard and issue tracking table` |
| C053 | PR #049 | `feat(water-ui): build Water Maintenance scheduling and repair crew assignment modals` |
| C054 | PR #050 | `test(water): add Pytest and Vitest coverage for water management module` |
| C055 | PR #051 | `feat(roads): create road_issues model and Alembic migration` |
| C056 | PR #052 | `feat(roads): implement /api/v1/roads damage, pothole, and inspection endpoints` |
| C057 | PR #053 | `feat(roads): implement road condition analytics and repair workflow service` |
| C058 | PR #054 | `feat(roads-ui): build Road Infrastructure dashboard and pothole tracker UI` |
| C059 | PR #055 | `feat(roads-ui): build Road Inspection logging and maintenance request modals` |
| C060 | PR #056 | `test(roads): add Pytest and Vitest coverage for road infrastructure module` |
| C061 | PR #057 | `feat(dept): create departments, officers, field_tasks, and inspection_reports models` |
| C062 | PR #058 | `feat(dept): implement /api/v1/departments CRUD, personnel, and SLA performance APIs` |
| C063 | PR #059 | `feat(field-ops): implement /api/v1/officers and /api/v1/tasks scheduling and workload APIs` |
| C064 | PR #060 | `feat(field-ops): implement inspection report submission and evidence upload endpoints` |
| C065 | PR #061 | `feat(dept-ui): build Department Management directory, detail, and personnel pages` |
| C066 | PR #062 | `feat(dept-ui): build Department Supervisor SLA monitoring and allocation view` |
| C067 | PR #063 | `feat(field-ops-ui): build Field Operations task board and officer workload analytics` |
| C068 | PR #064 | `feat(field-ops-ui): build Field Officer task execution and inspection report form` |
| C069 | PR #065 | `feat(field-ops-ui): build Inspection Evidence viewer and report history modal` |
| C070 | PR #066 | `test(dept): add Pytest tests for departments, officers, tasks, and inspections` |
| C071 | PR #066 | `test(field-ops-ui): add Vitest tests for department and field operations views` |
| C072 | PR #067 | `feat(geo): create city_zones and locations models and Alembic migration` |
| C073 | PR #068 | `feat(geo): implement /api/v1/locations geo-query, layer filter, and clustering APIs` |
| C074 | PR #069 | `feat(map-ui): build self-contained SVG interactive City Map with pan and zoom` |
| C075 | PR #070 | `feat(map-ui): implement priority-styled markers, category layers, and clustering` |
| C076 | PR #071 | `feat(map-ui): build City Map filter sidebar, zone inspector, and Map/List switcher` |
| C077 | PR #072 | `feat(map-ui): integrate interactive Location Picker into issue submission forms` |
| C078 | PR #073 | `test(geo): add Pytest geo-query and Vitest map filter tests` |
| C079 | PR #074 | `feat(analytics): implement /api/v1/analytics core KPIs and trend SQL aggregations` |
| C080 | PR #075 | `feat(analytics): implement area-wise, category, and priority breakdown endpoints` |
| C081 | PR #076 | `feat(reports): implement Daily, Weekly, Monthly, Department, and Complaint report builders` |
| C082 | PR #077 | `feat(reports): implement CSV and PDF report export endpoints` |
| C083 | PR #078 | `feat(dashboard-ui): build Main Municipal Overview dashboard with live Recharts` |
| C084 | PR #079 | `feat(analytics-ui): build Advanced Analytics workspace with multi-dimensional filters` |
| C085 | PR #080 | `feat(reports-ui): build Reports Center with preview and CSV/PDF export actions` |
| C086 | PR #081 | `test(analytics): add Pytest aggregation accuracy and CSV/PDF export tests` |
| C087 | PR #082 | `feat(notif): create notifications, announcements, and audit_logs models and migration` |
| C088 | PR #083 | `feat(notif): implement /api/v1/notifications and announcements endpoints` |
| C089 | PR #084 | `feat(notif): wire automatic notification triggers into complaint and task services` |
| C090 | PR #085 | `feat(admin): implement /api/v1/admin user, role, config, and audit log endpoints` |
| C091 | PR #086 | `feat(notif-ui): build Notification Center popover and Notifications/Announcements page` |
| C092 | PR #087 | `feat(search-ui): build Global Search bar and Ctrl+K command modal` |
| C093 | PR #088 | `feat(admin-ui): build Admin User, Role, Department, and Category management pages` |
| C094 | PR #089 | `feat(admin-ui): build Audit Logs viewer, System Settings, and Demo Data panel` |
| C095 | PR #090 | `test(admin): add Pytest and Vitest tests for notifications, search, and admin` |
| C096 | PR #091 | `feat(seed): implement idempotent PostgreSQL demo data seeder across all modules` |
| C097 | PR #092 | `fix(security): add rate limiting, security headers, and upload path sanitization` |
| C098 | PR #093 | `test(e2e-api): expand Pytest integration suite across all 14 API prefixes` |
| C099 | PR #094 | `test(ui): expand Vitest + RTL coverage across all frontend modules` |
| C100 | PR #095 | `test(e2e): configure Playwright E2E test harness and auth fixtures` |
| C101 | PR #096 | `test(e2e): add Playwright end-to-end journeys for Citizen, Officer, Supervisor, and Admin` |
| C102 | PR #097 | `style(a11y): refine responsive layouts, keyboard focus, and contrast across breakpoints` |
| C103 | PR #098 | `docs: write Architecture, Database ERD, and REST API reference documentation` |
| C104 | PR #099 | `chore(windows): add PowerShell setup, seed, and local dev launch scripts` |
| C105 | PR #100 | `perf: optimize Vite route code splitting and PostgreSQL composite indexes` |
| C106 | PR #101 | `chore(build): verify production frontend build and backend startup checks` |
| C107 | PR #102 | `docs: add v1.0.0 CHANGELOG and finalize README` |
| C108 | PR #102 | `chore(release): update PR and commit trackers for v1.0.0 completion` |
