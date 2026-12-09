# Contributing to UrbanPulse

Thank you for contributing to **UrbanPulse – Smart City Intelligence & Civic Management Platform**.

## Workflow
1. Pick the next planned PR from `docs/GITHUB_ROADMAP.md`.
2. Create a feature branch from `main` using the convention:
   - `feature/<scope>`
   - `fix/<scope>`
   - `test/<scope>`
   - `docs/<scope>`
   - `chore/<scope>`
   - `style/<scope>`
   - `perf/<scope>`
3. Implement the scope and add/update unit & integration tests.
4. Run backend (`pytest`, `ruff check`) and frontend (`npm run lint`, `npm test`, `npm run build`) checks.
5. Commit using Conventional Commits (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `style:`, `perf:`, `chore:`).
6. Open a Pull Request referencing the PR number in `docs/PR_TRACKER.md`.

## Rules
- Never commit `.env`, secrets, tokens, or passwords.
- Never create empty commits or empty PRs.
- All analytics must derive from PostgreSQL data—no hardcoded fake metrics.
