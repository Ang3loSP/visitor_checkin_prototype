# Visitor Check-In System

A web-based visitor check-in system built with Flask. Visitors submit a check-in form; staff log in to view all check-ins on an admin dashboard.

## Live Demo:
https://visitor-checkin-prototype.onrender.com/

## Features

- **Check-in form** — captures full name, phone number, person to visit & reason for visit
- **Server-side validation** — required fields, length & phone-format checks; re-renders the form with entered values kept; each field shows its own inline error
- **"Other" visitor** — pick "Other" in the dropdown and a name field appears
- **SQLite persistence** — check-ins survive server restarts (stdlib `sqlite3`)
- **Admin login** — `/admin` & `/api/visitors` are protected by a password login (sessions expire after 8 hours)
- **PII-aware admin view** — phone numbers are masked (`***-***-XXXX`) in the admin table; click to reveal per row
- **CSRF protection** — all POST forms require a per-session token
- **Rate limiting** — 6 check-in / login attempts per minute per IP
- **JSON API endpoint** — `GET /api/visitors` returns all records as JSON (login required)
- **Print-friendly admin view** — built-in print & refresh buttons; `@media print` strips shadows and shows crisp table borders
- **Neumorphic (soft UI) design** — raised/inset tactile surfaces, indigo primary accent, cool alabaster canvas, built entirely in pure CSS3 (no frameworks)

## Tech Stack

- **Backend:** Python 3 & Flask 3.1
- **Templating:** Jinja2 (via Flask's `render_template`)
- **Frontend:** HTML5 & CSS3 (vanilla JS for the "Other" field toggle, submit guard, live character count, PII phone reveal, search filter & API JSON modal)
- **Styling:** Pure CSS3 neumorphic design system in `static/styles.css` (CSS custom properties for elevation tokens, colors, radii); zero external CSS frameworks
- **Storage:** SQLite (Python standard library)
- **Auth:** Session-based login; password verified with `werkzeug.security` (no extra deps)

## Project Structure

```
visitor_checkin_prototype/
├── app.py                  # Flask app, routes, validation, security helpers
├── requirements.txt        # Python dependencies
├── test_app.py             # Unit & route tests (stdlib unittest)
├── visitors.db             # SQLite database (created on first run)
├── static/
│   └── styles.css          # Neumorphic design system & all page styling
└── templates/
    ├── index.html          # Check-in form
    ├── success.html        # Check-in confirmation page
    ├── admin.html          # Admin dashboard
    └── login.html          # Admin login
```

## Visual Design System

The UI uses a neumorphic (soft UI) aesthetic defined entirely in `static/styles.css`:

- **Canvas:** cool alabaster `#e4e9f0`
- **Elevation tokens:** `--neu-raised`, `--neu-raised-sm`, `--neu-inset`, `--neu-inset-sm`
- **Primary accent:** indigo `#4f46e5` / `#4338ca` for primary buttons, focus rings & active indicators
- **Text:** deep slate `#1e293b` primary; `#64748b` secondary; `#dc2626` error; `#059669` success
- **Shapes:** `24px` cards, `12px` inputs/buttons, `9999px` pills
- All interactive elements use smooth hover/active press transitions

## Routes

| Route | Method | Auth | Description |
|---|---|---|---|
| `/` | GET | — | Displays the check-in form |
| `/checkin` | POST | — | Validates & saves a visitor's details (CSRF + rate limited) |
| `/success/<id>` | GET | — | Confirmation page for a saved visitor |
| `/admin` | GET | login | Admin dashboard with all visitors, newest first |
| `/api/visitors` | GET | login | All visitor records as JSON |
| `/login` | GET/POST | — | Admin login |
| `/logout` | GET | — | Ends the admin session |

## Validation Rules

- **Full name** — required, 2–100 characters
- **Phone number** — required, 10–15 digits (spaces, hyphens & dots are stripped; `+` allowed). Masked as `***-***-XXXX` in the admin view.
- **Person to visit** — required, chosen from the dropdown, or a name typed when "Other" is selected (2–100 characters)
- **Reason for visit** — required, 5–1000 characters

## Getting Started

### Prerequisites

- Python 3.8 or later
- pip

### Installation & Running

1. Navigate to the project folder:
   ```
   cd visitor_checkin_prototype
   ```

2. (Recommended) Create & activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # macOS/Linux
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Run the app:
   ```
   python app.py
   ```
   In VS Code's terminal, activate the venv (or pick the interpreter via **Python: Select Interpreter**) — then `python app.py` uses the venv's Python.

5. Open your browser & go to:
   - Check-in form: `http://localhost:5000/`
   - Admin login: `http://localhost:5000/login` (default password: `admin`)

### Cleaning the database

To wipe all check-ins (e.g. after manual testing), stop the app and delete the database file — it is recreated empty on the next run:

```
Remove-Item visitors.db     # PowerShell
rm visitors.db              # macOS/Linux
```

The automated tests never touch `visitors.db` — they use a temporary database deleted on teardown.

### Configuration (environment variables)

| Variable | Default | Purpose |
|---|---|---|
| `ADMIN_PASSWORD` | `admin` | Admin login password |
| `SECRET_KEY` | random per run | Session signing key — set a fixed value so logins survive restarts |
| `VISITOR_DB` | `visitors.db` | Path to the SQLite database file |
| `FLASK_DEBUG` | `0` | Set to `1` for the debugger (never in production) |
| `FLASK_HOST` | `127.0.0.1` | Interface to bind (use `0.0.0.0` to expose on the network) |
| `FLASK_PORT` | `5000` | Port to bind |
| `RATE_LIMIT_ENABLED` | `1` | Set to `0` to disable rate limiting (e.g. in tests) |

Example:
```
$env:ADMIN_PASSWORD = "a-long-password"; $env:SECRET_KEY = "change-me"; python app.py
```

## Running the Tests

```
python -m unittest -v
```

Adds nothing to `requirements.txt` — uses the built-in `unittest` module and Flask's test client.

## Remaining Limitations (Prototype Stage)

- **No TLS/HTTPS** — the app itself is HTTP; put a reverse proxy (nginx/Caddy) in front in production
- **Single shared admin password** — no per-user accounts, roles, or password reset
- **In-memory rate limiting** — the per-IP counter resets when the server restarts
- **Phone numbers are PII** — Data Protection legislation may apply if this leaves the prototype stage

## Possible Future Improvements

- Per-user admin accounts & role-based access
- Check-out feature & visit duration tracking
- CSV/PDF export of visitor logs
- Audit log of admin actions

## Author

Angelo Puza — Full Stack Web & Software Development student, AIE
