# Diet Management Website: Architecture

## 1. Overview

A web app where one **admin** (the dietitian) manages a small group of **clients**.

- **Admin** can view and edit every client's details, build and edit each client's weekly diet timetable (add/remove foods per meal slot), manage the food library, and record weight check-ins.
- **Client** has a read-only view of their own data: weight progress (gain/loss status) and their weekly diet timetable.

## 2. Tech Stack

| Layer | Choice |
|---|---|
| Backend | FastAPI (Python 3.11+), Pydantic v2 |
| Database | MongoDB, accessed via Motor (async driver) |
| Auth | OAuth2 password flow with JWT bearer tokens (FastAPI's `OAuth2PasswordBearer`) |
| Cross-origin | FastAPI `CORSMiddleware`, restricted to the frontend origin |
| Frontend | React + TypeScript (Vite), Tailwind CSS |
| Package manager | pnpm |

## 3. System Diagram

```
┌──────────────────────┐        HTTPS / JSON         ┌───────────────────────────┐
│  React + TS + Tailwind│ ─────────────────────────▶ │        FastAPI            │
│  (Vite SPA)           │ ◀───────────────────────── │  CORS → Auth → Routers    │
│  - AuthContext        │     Bearer JWT in header    │  → Services → Repositories│
│  - API client         │                             └─────────────┬─────────────┘
│  - Role-based routes  │                                           │ Motor (async)
└──────────────────────┘                                           ▼
                                                           ┌───────────────┐
                                                           │    MongoDB    │
                                                           └───────────────┘
```

## 4. Roles and Permissions

| Action | Admin | Client |
|---|---|---|
| List all clients | Yes | No |
| View/edit a client's details | Yes | Own profile, read-only |
| Create/edit/remove timetable entries | Yes | No |
| View own timetable | Yes (any client) | Own only |
| Manage food library | Yes | Read-only |
| Record weight | Yes (any client) | Own only (see open decisions) |
| View weight progress | Yes (any client) | Own only |

**Enforcement happens on the backend.** Hiding buttons in the UI is only a convenience. Every client-scoped endpoint takes the user ID from the JWT, never from a client-supplied ID, unless the caller is an admin.

## 5. Data Model (MongoDB)

### `users`
| Field | Notes |
|---|---|
| `_id` | ObjectId |
| `name`, `email` | email is unique-indexed |
| `password_hash` | bcrypt/argon2, never returned by the API |
| `role` | `"admin"` or `"client"` |
| `is_active` | soft-disable a client |
| `created_at` | |

### `client_profiles`
One per client user.
| Field | Notes |
|---|---|
| `user_id` | unique index, references `users` |
| `age`, `height_cm` | |
| `start_weight_kg`, `goal_weight_kg` | used for progress calculation |
| `notes` | admin-only free text |
| `updated_at` | |

### `foods`
| Field | Notes |
|---|---|
| `name` | unique-indexed |
| `serving_unit` | e.g. g, cup, piece |
| `calories`, `protein_g`, `carbs_g`, `fat_g` | per serving |

### `diet_plans`
One document per client. The weekly timetable is embedded, since it is always read and written as a whole and is small.
```
{
  user_id,
  days: {
    mon: { breakfast: [item], lunch: [item], snack: [item], dinner: [item] },
    tue: { ... }, ... sun
  },
  updated_at
}
item = { food_id, food_name (snapshot), quantity, calories (snapshot) }
```
Names and calories are snapshotted into each item so an old plan doesn't change if a food is later edited.

### `weight_logs`
| Field | Notes |
|---|---|
| `user_id` | indexed |
| `date` | one log per client per day (compound unique index on `user_id` + `date`) |
| `weight_kg` | |
| `logged_by` | user id of whoever entered it |

### Indexes
`users.email` (unique), `client_profiles.user_id` (unique), `foods.name` (unique), `diet_plans.user_id` (unique), `weight_logs(user_id, date)` (unique, descending date).

## 6. API Design

Base path `/api/v1`. All routes except login require a valid bearer token.

### Auth
- `POST /auth/login`: OAuth2 password form, returns access token (and refresh token, see below)
- `POST /auth/refresh`: new access token
- `GET /auth/me`: current user and role

### Clients (admin)
- `GET /clients`: list clients (search, pagination)
- `POST /clients`: create client (user + profile)
- `GET /clients/{id}`: full details
- `PATCH /clients/{id}`: update details
- `DELETE /clients/{id}`: deactivate

### Foods
- `GET /foods`: any authenticated user
- `POST /foods`, `PATCH /foods/{id}`, `DELETE /foods/{id}`: admin only

### Diet plan
- `GET /clients/{id}/diet-plan`: admin, or the client if `{id}` is their own
- `POST /clients/{id}/diet-plan/entries`: admin, add a food to a day and meal
- `PATCH /clients/{id}/diet-plan/entries/{entry_id}`: admin, change quantity or move
- `DELETE /clients/{id}/diet-plan/entries/{entry_id}`: admin, remove

### Weight
- `GET /clients/{id}/weight-logs`: history
- `POST /clients/{id}/weight-logs`: add a log
- `GET /clients/{id}/progress`: computed summary (start, current, goal, change, status: gaining/losing/on-track, percent to goal)

Convenience aliases `GET /me/diet-plan`, `GET /me/weight-logs`, `GET /me/progress` for the client dashboard.

## 7. Backend Structure

```
backend/
  app/
    main.py              # app factory, CORS, router registration
    core/
      config.py          # env settings (pydantic-settings)
      security.py        # hashing, JWT create/verify
      deps.py            # get_current_user, require_admin, require_self_or_admin
    db/
      mongo.py           # Motor client, index creation on startup
    models/              # Pydantic schemas (request/response + DB shapes)
    repositories/        # all Mongo queries live here
    services/            # business logic (progress calc, plan edits)
    routers/
      auth.py  clients.py  foods.py  diet_plans.py  weight.py
  tests/
  pyproject.toml
  .env.example
```

Layering: routers handle HTTP and dependencies, services hold logic, repositories are the only code that touches Mongo.

## 8. Authentication and Security

- Login uses the OAuth2 password flow. The server returns a short-lived **access token** (about 15–30 min).
- Optionally add a longer-lived **refresh token** in an httpOnly cookie. If skipped, keep access tokens at a few hours and re-login on expiry.
- Passwords hashed with argon2 or bcrypt.
- JWT claims: `sub` (user id), `role`, `exp`.
- `require_admin` and `require_self_or_admin` dependencies guard routes.
- CORS: allow only the configured frontend origin(s), with credentials only if cookies are used.
- Validate all input with Pydantic; return generic errors on login failure; rate-limit the login route.
- Secrets (JWT secret, Mongo URI) come from environment variables, never committed.
- There is no public signup. The first admin is seeded by a script, and clients are created by the admin.

## 9. Frontend Structure

```
frontend/
  src/
    api/                 # typed fetch/axios client, one module per resource
    auth/                # AuthContext, token storage, ProtectedRoute, RoleRoute
    components/           # shared UI (Button, Table, Modal, Chart wrapper)
    features/
      admin/
        ClientList/  ClientDetail/  TimetableEditor/  FoodLibrary/
      client/
        Dashboard/  WeightProgress/  TimetableView/
    pages/               # Login, NotFound
    routes.tsx           # role-based routing
    types/               # shared TS types mirroring API schemas
    main.tsx
  tailwind.config.ts
  vite.config.ts
  package.json           # managed with pnpm
```

### Pages
- **Login:** one page, redirects by role after sign-in.
- **Admin:** client list, client detail/edit, timetable editor (weekly grid, add/remove foods per meal slot), food library, weight entry.
- **Client:** dashboard with a weight chart and status card (start, current, goal, change), and a read-only weekly timetable grid.

### Frontend conventions
- Route guards check role from the decoded token or `/auth/me`, redirecting unauthorized users.
- Server state via TanStack Query (caching, refetch after edits); light global state otherwise.
- Charting via Recharts (or similar) for the weight line.
- Tailwind for all styling; mobile-first since clients will mostly view on phones.

## 10. Key Flows

**Login:** user submits credentials → `POST /auth/login` → token stored → `GET /auth/me` → redirect to admin or client home.

**Admin edits a timetable:** open client → timetable editor loads `GET /clients/{id}/diet-plan` → admin picks a day, meal slot and food → `POST .../entries` → plan refetched and grid updates.

**Client views progress:** dashboard calls `GET /me/progress` and `GET /me/diet-plan` → status card and chart render from the response.

**Progress calculation (server side):** current weight is the latest log. Change is current minus start. Status compares the direction of change against the goal direction (losing vs gaining goal). Percent to goal is change divided by (goal minus start).

## 11. Configuration

Backend `.env`: `MONGO_URI`, `MONGO_DB_NAME`, `JWT_SECRET`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `CORS_ORIGINS`.

Frontend `.env`: `VITE_API_BASE_URL`.

## 12. Testing

- Backend: pytest with an async test client and a throwaway Mongo database. Priority tests are permission boundaries (client cannot read another client's data, client cannot write a plan) and the progress calculation.
- Frontend: Vitest and React Testing Library for route guards and the timetable editor.

## 13. Deployment (suggested)

- MongoDB Atlas (free tier is enough).
- Backend on any container host (Render, Railway, Fly.io) behind HTTPS.
- Frontend built with `pnpm build` and served as static files (Vercel, Netlify, Cloudflare Pages).

## 14. Build Order

1. Backend skeleton, config, Mongo connection, admin seed script
2. Auth (login, JWT, `me`, role dependencies)
3. Client CRUD
4. Food library
5. Diet plan endpoints and timetable editor
6. Weight logs and progress endpoint
7. Client dashboard
8. Tests, polish, deployment

## 15. Open Decisions

- **Who logs weight?** Currently assumed to be both admin and client (client for self only). Restrict to admin only if you want check-in-style tracking.
- **Weekly repeating plan vs date-specific plans.** The design above uses a weekly repeating plan. Date-specific plans would need a different `diet_plans` shape.
- **Refresh tokens:** worth the extra complexity or not for a handful of users.
- **Macros display:** show calories only, or full macros per meal and per day.