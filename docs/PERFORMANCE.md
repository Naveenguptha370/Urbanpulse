# Performance & Indexing Notes

- Indexed columns: `complaints.status`, `complaints.priority`, `complaints.department_id`, `complaints.created_at`.
- Frontend uses TanStack Query `staleTime: 30_000` to minimize redundant API calls.
