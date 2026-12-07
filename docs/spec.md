# Accountable MVP Specification

## Concerns and decisions to confirm

- **Activity ownership:** This spec treats each activity as belonging to exactly one contact or one deal. If users need the same call or note to appear in both timelines, the model will need to support two links.
- **Stage probabilities:** The intent does not give default close probabilities. This spec proposes New 10%, Qualified 25%, Proposal 50%, Negotiation 75%, Won 100%, and Lost 0%. Confirm these before treating them as business policy; probabilities can still be edited per deal and reset when its stage changes.
- **Local data:** The MVP has no backup or sync. A machine failure or manually deleted database can lose data. Make the database location and reset command explicit in the run instructions.
- **Single-user local security:** There is no sign-in. The app should bind to localhost only; anyone with access to the same computer can use the CRM data.

## Product overview

Accountable is a local, single-user sales CRM for a salesperson managing organizations, contacts, deals and follow-ups. It runs on the user's computer, starts with realistic sample data, and persists changes across refreshes and restarts. The MVP is desktop-first, light mode, and has no external integrations.

## MVP requirements

### Navigation and pages

The app has five main sections, reachable from persistent primary navigation:

1. **Dashboard** — default landing page with sales outcomes, open pipeline, funnel, activity and follow-up summaries.
2. **Organizations** — searchable, sortable company table and organization detail pages with linked contacts and deals.
3. **Contacts** — searchable, sortable table with Lead, Qualified and Customer status filters; contact detail pages include organization and timeline.
4. **Deals** — searchable, sortable table; deal detail pages include deal information and timeline. Open deals past expected close date are visibly marked late.
5. **Pipeline** — six-stage board: New, Qualified, Proposal, Negotiation, Won and Lost.

Every organization, contact and deal table supports create, view, edit and delete. Deletion requires confirmation explaining the impact and is rejected while linked records remain. The user must remove links or linked records first. Contacts are not duplicated into a separate leads list; Lead is a contact status.

### Dashboard

Use a rolling six-month view for month-by-month charts, including the current month and the five preceding months. Use a visually prominent overview with:

- Won deal count and revenue by month in a bar chart, based on actual close date.
- Won revenue trend in a line chart, based on actual close date.
- Current open pipeline value and weighted expected revenue. Weighted expected revenue is the sum of deal value multiplied by close probability.
- Pipeline funnel by stage, showing total value for each stage; exclude Won and Lost from open pipeline totals, but show outcomes in the won revenue chart.
- Recent activity, including user logged activities and automatic stage changes, newest first.
- Follow-ups due soon and overdue. Incomplete follow-ups remain visible until marked done; overdue means due date is before today.

All figures are derived from persisted records and update immediately after a deal or follow-up changes. Display currency as US dollars everywhere.

### Organizations

Fields: name (required), website, industry and notes. An organization can have many contacts and deals. Detail view shows its fields and linked contacts/deals, with links to their detail pages.

### Contacts

Fields: first name and last name (required), email, phone, job title, organization (optional), and status (Lead, Qualified or Customer). Detail view shows contact fields, organization and a chronological timeline of activities and deal stage changes relevant to the contact.

### Deals

Fields: name (required), organization (required), primary contact (optional; if provided, it must belong to the selected organization), stage, value (USD), probability (0–100%), and expected or actual close date. Deal detail shows all fields, linked organization and contact, and the timeline.

Default stage probabilities proposed for new deals and stage transitions:

| Stage | Probability |
| --- | ---: |
| New | 10% |
| Qualified | 25% |
| Proposal | 50% |
| Negotiation | 75% |
| Won | 100% |
| Lost | 0% |

When a deal changes stage, its probability becomes that stage's default, including when a probability was previously set by hand. When it moves to Won or Lost, set actual close date to the date of the move. Reopening a Won/Lost deal clears the actual close date and returns to an expected close date. Keep expected date semantics clear in the UI: open deals have an expected close date; closed deals have an actual close date. A deal is late only while open and when its expected close date is before today.

### Pipeline

Render one column per stage in the defined order. Cards show deal name, organization, value, probability, close date, weighted amount and late status where applicable. Show total value and expected revenue for all open deals at board level and per column. Won and Lost cards remain visible in their columns but are excluded from open totals.

Drag and drop changes stage or order. Dropping within a column changes the card's saved position; dropping into another column changes stage and applies the target stage probability. Persist both changes immediately. A new deal created from a column starts at that stage and uses its default probability. Provide a non-drag interaction (such as a stage selector) for keyboard and assistive technology users.

### Activities and follow-ups

An activity belongs to exactly one contact or one deal. Fields: type (Note, Call or Email), description, occurred-at date/time, optional follow-up date and follow-up-done flag. Users can add activities from contact or deal details, and edit or delete them. Timelines are newest first. Activities attached to a deal should also be visible in the primary contact's timeline when that contact is set, so a person can see the history of their relationship; if activities must remain single-owner, this visibility should be implemented as a timeline query rather than a second activity link. Follow-ups appear on the dashboard until marked done.

Each deal stage change creates an immutable system timeline event describing old and new stage and timestamp. Show it in the deal timeline, in the primary contact timeline when applicable, and in dashboard recent activity. Users do not edit or delete system events.

### Persistence, setup and sample data

- Frontend: TypeScript, React and Vite in `frontend/`.
- Backend: Python 3.12, FastAPI and SQLAlchemy Core in `backend/`; SQLite stores application data locally.
- Frontend communicates with backend through a JSON API. Database access uses SQLAlchemy Core; do not write raw SQL.
- Seed realistic sample data on a new database: varied organizations and contacts, deals across all stages, closed deals in prior months, future and late open deals, and upcoming/overdue follow-ups.
- `npm run dev` starts the app locally; bind the backend to loopback only. `npm run seed` resets the database to sample data. Document these in `docs/STATUS.md` and keep `README.md` unchanged.
- Data persists through refresh and application restart. The app needs no internet connection during ordinary use.

## Design direction

### Brand system

Follow `/.agents/skills/brand/SKILL.md`:

- Instrument Sans for headings and body, Instrument Serif for occasional accent copy, and JetBrains Mono for code, identifiers and compact numerical details.
- Light mode only: page background `#F0F4F5`; white panels and cards; Midnight ink `#073B4C`.
- Sea Green `#06D6A0`, Marigold `#FFC145`, and Coral `#F78C6B` distinguish adjacent pipeline stages or chart series. Cerulean `#118AB2` and Raspberry `#EF476F` extend the palette for information and alerts.
- Bright Sea Green and Marigold need darkened text shades on light surfaces. Use Raspberry for overdue/late states with clear text labels or icons, not color alone.
- Use rounded, borderless surfaces; avoid one-edge panel borders, top rules and excessive gradients. Keep labels short and in plain business English. Always pair money amounts with currency.

### Layout and interaction

Use a stable desktop shell with a left navigation rail, a compact top bar for page title, contextual actions and global search, and a scrollable main content area. Keep the visual hierarchy calm and information-dense without crowding. Tables should have readable row spacing, clear sortable headings, sticky or persistent search/filter controls, and explicit empty, loading and error states.

Detail pages should lead with the record name and key facts, show edit/delete actions in a consistent location, and place linked records and timeline in clear sections. Use dialogs for create/edit forms where short, and full pages where a form or detail view needs room. Confirm deletes with the record name and explain why deletion may be blocked.

The dashboard should feel like a polished sales cockpit: a restrained set of metric cards above the charts, a clear funnel/pipeline visualization, and activity/follow-up panels below. Charts need titles, units, date labels and accessible summaries. Avoid decorative charting that obscures the underlying amounts.

The pipeline board should use distinct but coordinated stage accents, horizontally scrollable columns on desktop widths that cannot fit all six, clear drop targets, and cards with compact, scannable deal details. Communicate drag state and late status visibly. Preserve keyboard operability for stage changes and card ordering where practical.

### Responsive and accessibility boundary

The supported MVP target is laptop/desktop, not phone layout. Still support ordinary browser zoom and narrower desktop windows without clipping controls: allow horizontal scrolling for the pipeline and table overflow where needed. Use semantic headings, labeled controls, visible focus indicators, keyboard-accessible forms and actions, and status cues that do not rely on color alone.

## Data and behavior rules

- Organization deletion is blocked if contacts or deals refer to it.
- Contact deletion is blocked if a deal or activity refers to it; remove/update those links first.
- Deal deletion is blocked while activities or other records refer to it; remove/update those links first.
- Validate required fields, email formatting when supplied, probability range, date validity, and organization/contact consistency at the API boundary and in forms.
- Persist deal stage and position changes, activities, follow-up completion and all record edits.
- Use a consistent local date convention for date-only values, and store event timestamps consistently so overdue and timeline ordering behave predictably.

## Verification and acceptance

The MVP is complete when all intent success criteria are met: CRUD and search/sort/filter work; links and timelines are correct; pipeline drag/drop and ordering persist; totals recalculate; late deals and follow-ups are clear; charts reflect the underlying data; seed/reset and local startup work; and changes survive refresh and restart.

Verification includes Vitest frontend unit tests, pytest backend unit tests, and Playwright end-to-end tests using the project's installed Chrome. `npm test` runs all suites with an isolated test database. Before calling the MVP done, walk every section and action in a real browser, inspect screens visually, and confirm the browser console has no errors.
