# Accountable MVP status

## Implemented to date

- Added a FastAPI and SQLite backend for organizations, contacts, deals, activities, timelines, stage history, pipeline data and dashboard summaries.
- Added sample records, local persistence, input checks, linked-record delete blocks and stage-change defaults.
- Added a React workspace with Dashboard, Organizations, Contacts, Deals and Pipeline views, record forms, detail pages, timelines, follow-ups and sortable/searchable tables.
- Added backend, frontend and Playwright test scaffolding.

## Remaining before MVP acceptance

- Add activity edit/delete controls and complete linked-record navigation.
- Expand the unit and end-to-end coverage to the workflows listed in `docs/plan.md`.
- Build and run the app, inspect every page in Chrome, and fix any issues found.

## Run locally

From the repository root, with Node.js 24+ and Python 3.12 available:

```sh
npm install
npm run dev
```

Open `http://127.0.0.1:5173`. The backend binds to `127.0.0.1:8000` and stores data in `accountable.db` in the repository root.

To reset all local data to the sample dataset:

```sh
npm run seed
```

The reset is destructive. Backend tests use a temporary database file, separate from `accountable.db`.

## Verification status

Implementation is in progress. The requested test suites and real-browser acceptance walkthrough have not been completed in this environment: the available Python launcher points to an inaccessible Python installation, and npm dependency installation could not reach the npm registry.
