# Accountable MVP Implementation Plan

## Files that change

- `backend/`: FastAPI app, SQLAlchemy Core schema/data access, validation, API routes, sample-data seeding, and backend unit tests.
- `frontend/`: React/Vite shell, navigation, record tables and detail pages, forms, dashboard, pipeline, styling, and Vitest unit tests.
- `tests/` or the project-level Playwright configuration: end-to-end workflows and browser setup, using the repository's existing test layout where present.
- `package.json` and backend dependency/configuration files: startup, seed/reset, and test commands.
- `README.md` remains unchanged. Put run and reset instructions in `docs/STATUS.md` as required by the spec.
- `docs/STATUS.md`: record delivered work and the documented local startup/reset commands as implementation progresses.

## Order of work

### Phase 1 — Project foundation and persistence

1. Establish the backend/frontend structure, local development command, API client conventions, and test database configuration.
2. Define SQLite tables, relationships, constraints, date handling, and SQLAlchemy Core access for organizations, contacts, deals, activities, and immutable stage-change events.
3. Implement validation and persistence boundaries, including deletion blocking and contact/organization consistency.
4. Add realistic sample data and the reset command; keep the backend bound to loopback.

### Phase 2 — App shell and core records

1. Build the branded desktop shell, primary navigation, page headers, reusable loading/error/empty states, and accessible form controls.
2. Implement organization, contact, and deal API operations and searchable, sortable tables with create, view, edit, and confirmed delete flows.
3. Build detail pages and linked-record navigation; add contact status filters and late-deal indicators.
4. Ensure CRUD changes persist across refresh and restart.

### Phase 3 — Activities and timelines

1. Implement activity create/edit/delete, single-owner storage, follow-up completion, and validation.
2. Add newest-first timelines on contacts and deals, including deal activity in the primary contact timeline.
3. Record immutable stage-change events and surface them in deal/contact timelines and recent activity.

### Phase 4 — Pipeline and dashboard

1. Build the six-stage pipeline with stage-specific defaults, deal creation from a column, drag/drop stage changes and saved within-column ordering.
2. Add an accessible non-drag stage/order interaction and persist board changes immediately.
3. Calculate board and column open totals/weighted revenue, excluding Won and Lost; display late status.
4. Implement dashboard metrics, six-month won charts, funnel, recent activity, and upcoming/overdue follow-ups from persisted data.

### Phase 5 — Integration and acceptance

1. Refine responsive desktop overflow behavior, keyboard access, focus states, labels, currency/date presentation, and brand consistency across all screens.
2. Run unit suites, then Playwright end-to-end workflows against an isolated database.
3. Walk every section and action in a real browser, inspect each screen visually, and check the browser console for errors.
4. Fix issues found, verify refresh/restart persistence and seed reset, and update `docs/STATUS.md` with commands and completion status.

## Risks

- **Stage probability policy is proposed, not confirmed.** The defaults (10%, 25%, 50%, 75%, 100%, 0%) affect weighted revenue; confirm them before treating them as final business policy.
- **Date semantics can drift.** Use a consistent local convention for date-only close/follow-up values and consistent timestamps for activities and stage events, especially around midnight and overdue calculations.
- **Pipeline ordering and stage changes are coupled.** Persist order and stage atomically enough to avoid cards jumping or totals becoming stale after a move or refresh.
- **Delete rules span linked records.** Enforce blocks at the API/data boundary as well as explaining them in the UI so no alternate path bypasses the rule.
- **Dashboard values must agree with records.** Derive charts and totals from persisted data and cover close dates, open/closed exclusions, and weighted revenue in tests.
- **Local-only operation has no recovery service.** Clearly document the database location and reset command; reset is intentionally destructive to user data.
- **The spec has an activity visibility nuance.** Activities remain owned by one contact or deal, while deal activities and stage events also appear in the primary contact timeline through queries.

## Proof

### Spec traceability

| Spec requirement | Planned work | Proof |
| --- | --- | --- |
| Navigation and five pages | Phase 2 app shell and record pages; Phase 4 Dashboard and Pipeline | Startup flow; exercise every section in Playwright |
| Organization, contact, and deal fields, links, CRUD, search, sort, filters, and delete rules | Phase 1 schema, validation, API; Phase 2 tables and detail pages | Backend validation/CRUD/delete unit tasks; CRUD and linked-record E2E workflows |
| Deal defaults, stage transitions, close-date semantics, and late status | Phase 1 data rules; Phase 2 late-deal display; Phase 4 pipeline transitions | Backend stage/date/late unit tasks; pipeline E2E checks probability, dates, and late status |
| Pipeline stages, cards, ordering, totals, weighted revenue, and accessible controls | Phase 4 pipeline | Frontend totals/accessibility unit tasks; E2E cross-stage and within-column moves, keyboard control, refresh persistence |
| Activities, follow-ups, timelines, and immutable stage events | Phase 3 | Backend ownership/follow-up/timeline unit tasks; activity and timeline E2E workflows |
| Dashboard six-month charts, funnel, metrics, recent activity, and follow-ups | Phase 4 dashboard | Aggregation and chart-data unit tasks; E2E confirms values update with deal/follow-up changes |
| SQLite persistence, local startup, loopback binding, seed/reset, and no internet dependency in normal use | Phase 1 | Startup, reset, refresh/restart persistence E2E checks |
| Brand, desktop layout, accessibility, and browser quality | Phase 2 shell; Phase 5 refinement and visual acceptance | Frontend state/accessibility unit tasks; browser visual inspection and console check |

### Unit tasks

- Backend pytest: required-field, email, probability, date, and organization/contact validation; CRUD persistence; deletion blocking; stage probability/date transitions; late-deal calculation; activity ownership and follow-up completion; timeline visibility/order; dashboard aggregation; and sample-data reset.
- Frontend Vitest: table search/sort/filter behavior; form validation and accessible stage changes; late/follow-up labels; pipeline totals and weighted amounts; dashboard chart data and date windows; and empty/loading/error states.

### End-to-end tasks

- Playwright startup flow: run the documented local command, open the browser, land on Dashboard, and confirm sample data is present in every section.
- Organizations, Contacts, and Deals: create, search, sort, open details, edit, confirm deletion, verify linked-record deletion blocks, then verify successful deletion after links are removed.
- Contacts: filter Lead, Qualified, and Customer; verify organization links and relevant timeline history.
- Pipeline: create a deal in a chosen column; drag it across stages and within its column; use the keyboard-accessible stage control; verify probability, order, totals, late status, and persistence after refresh.
- Activities: log, edit, complete, and delete notes/calls/emails; verify newest-first timelines, contact visibility for deal activity, automatic stage events, and upcoming/overdue dashboard follow-ups.
- Dashboard: change deal/follow-up data and verify six-month chart values, funnel, open pipeline totals, and recent activity update to match.
- Persistence and visual acceptance: verify edits survive refresh and app restart, run the seed reset, inspect every screen in a real browser, and confirm no browser console errors.
