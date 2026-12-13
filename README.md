# AssistantScheduler
![Tests](https://github.com/SethSorrellDev/AssistantScheduler/actions/workflows/tests.yml/badge.svg)

A shift scheduling and workforce management web app built with Flask, featuring role-based dashboards, live in-app notifications, and full audit logging.

![Demo](demo.gif)

## Overview

AssistantScheduler helps managers build and maintain employee shift schedules while giving employees real-time visibility into their own upcoming work. When a manager creates, edits, or deletes a shift, the affected employee is notified instantly — no page refresh required.

**Live demo:** [assistantscheduler.onrender.com](https://assistantscheduler.onrender.com)

Hosted on Render's free tier, so the first request after a period of inactivity may take 30-60 seconds to wake up. The shared identity service that handles sign-in runs on an always-on paid instance, so sign-in itself never waits on a cold start.

**Demo access:** available on request. Access is by invitation: a sign-in only sees the app once a manager has added that email under Employees.

## Features

- **Role-based access control** — separate dashboards and permissions for Managers and Employees (Service Sales Reps, Assistants)
- **Shift management** — create, edit, and delete shifts with route assignment, PPE requirements, and notes
- **Real-time notifications** — powered by Flask-SocketIO with per-user rooms, so updates appear live without polling or refreshing
- **Audit logging** — every create/update/delete action is recorded with the acting user and timestamp, visible to managers
- **AI scheduling assistant** — managers describe changes in plain English; Claude proposes shift changes that are validated server-side and confirmed before anything is saved
- **Employee & route management** — manager tools for maintaining employee records and delivery routes/stops
- **Shared sign-in** — credentials are verified by a separate identity service (RS256 JWTs checked against its public JWKS); new accounts have no local password, and any legacy bcrypt hash is erased the first time an account links to its identity
- **Secure sessions** — HttpOnly, Secure, and SameSite-flagged session cookies

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Real-time | Flask-SocketIO, eventlet |
| Database | PostgreSQL (production), SQLite (local dev) |
| ORM / Migrations | SQLAlchemy, Flask-Migrate (Alembic) |
| Auth | Shared identity-service (Spring Boot, RS256 JWT) for credentials; Flask-Login for the browser session; PyJWT |
| Forms | Flask-WTF |
| AI | Anthropic API (Claude tool use) |
| Production server | Gunicorn (eventlet worker) |
| Hosting | Render |

## Architecture Notes

- **Notifications** are written to the database *and* pushed live via a `notify_user()` service helper, which emits a SocketIO event scoped to a `user_{id}` room — ensuring updates only ever reach the intended recipient's active session.
- **Blueprints** separate manager and employee routes (`app/manager`, `app/employee`) for clear permission boundaries.
- **Session cookies** are configured with `SameSite=Lax` and `Secure=True` in production to reduce cross-site request risks.

## AI Scheduling Assistant

Managers can describe schedule changes in plain English, for example
*"Put Devon Patel on Downtown Run December 15th from 5am to 2pm"*, and the app
turns them into proposed shift changes.

**How it works**

1. The request goes to Claude through the Anthropic API with three tools:
   `create_shift`, `cancel_shift`, and `ask_clarification`.
2. The model never touches the database. It only proposes structured actions,
   using employee, route, and shift IDs from a list the server provides.
3. Server code validates every proposal: the employee and route must exist,
   times must be valid, and the overlap check must pass.
4. The manager reviews a preview (green = ready, red = conflict) and clicks Confirm.
5. Confirming re-validates everything, then runs the normal path: the shift is
   saved, the employee gets a live notification, and a `shift_created_ai` or
   `shift_cancelled_ai` entry is written to the audit log.

Missing details (route, date, times) are never guessed; the assistant asks a
clarifying question instead. The API key is read server-side only, and tests mock
the API client, so the suite makes no real API calls.

## Signing In

Sign-in is delegated to a shared identity service that also backs my other portfolio apps. This app keeps its own roles table and links each person to their identity by the token's `sub` claim, falling back to email on first login. An account that is already linked to a different identity is refused.

- **Access is by invitation.** A manager adds an employee's email under Employees; that person then signs in with their identity-service account.
- **Sign-in is resilient to a slow identity service.** The identity service runs on an always-on paid instance, but the app still retries connection errors and 502/503/504 responses for several seconds before showing "The sign-in service is waking up."

### Local development

Sign-in needs a running identity-service. By default the app looks for it at `http://localhost:8081`; point it elsewhere with the `IDENTITY_URL` environment variable (for example the deployed service's URL).

```bash
export IDENTITY_URL=https://identity-service-c5ab.onrender.com
flask run
```

## Demo Data

`seed_demo.py` fills an empty database with a fictional roster, routes, stops and two weeks of upcoming shifts, so the manager dashboard has something to show.

```bash
python seed_demo.py            # add demo data (safe to re-run)
python seed_demo.py --remove   # delete everything it created
```

It also adds a demo manager and a short audit trail, so the Audit Log page has believable activity. Demo people use `@demo.invalid` emails and a placeholder identity link, so no real sign-in can ever be attached to them.

## Getting Started

### Prerequisites

- Python 3.12+
- PostgreSQL (or SQLite for local development)

### Setup

```bash
# Clone the repo
git clone https://github.com/SethSorrellDev/AssistantScheduler.git
cd AssistantScheduler

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file (or export these directly) before running the app:

| Variable | Description | Required |
|---|---|---|
| `SECRET_KEY` | Flask session signing key | Yes |
| `DATABASE_URL` | PostgreSQL connection string | Yes (falls back to local SQLite if unset) |
| `IDENTITY_URL` | Base URL of the shared identity service | Yes (defaults to `http://localhost:8081`) |
| `ANTHROPIC_API_KEY` | Anthropic API key for the AI scheduling assistant | Required for the assistant |
| `AI_MODEL` | Claude model for the assistant (defaults to `claude-haiku-5-5`) | No |
| `FLASK_ENV` | Set to `production` in deployed environments | Recommended |

### Database Setup

```bash
flask db upgrade
```

### Running Locally

```bash
flask run
```

Visit `http://127.0.0.1:5000` in your browser.

### Running in Production

```bash
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:$PORT run:app
```

## Testing

50 tests via pytest, running in CI (GitHub Actions) on every push.

```bash
pip install -r requirements-dev.txt
pytest
```

## Project Structure

```
AssistantScheduler/
├── app/
│   ├── ai/              # AI scheduling assistant (tool-calling service & routes)
│   ├── employee/       # Employee-facing routes & templates
│   ├── manager/         # Manager-facing routes & templates
│   ├── models.py        # SQLAlchemy models
│   ├── scheduling.py    # Shift overlap check used by the assistant
│   ├── services.py      # Shared service helpers (notifications, audit logging)
│   └── __init__.py      # App factory
├── migrations/           # Alembic migration history
├── tests/                # Test suite
├── config.py              # App configuration
└── run.py                 # Entry point
```

## Roadmap / Possible Next Steps

- Employee self-service shift swap requests
- Email notifications in addition to in-app
- Manager-facing analytics on scheduling patterns

## License

MIT — see [LICENSE](LICENSE).
