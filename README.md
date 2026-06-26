# Visitor Check-In System (Prototype)

A simple web-based visitor check-in system built with Flask. Visitors check in through a form, & staff can view all check-ins on an admin dashboard.

## Features

- **Check-in form** — captures full name, phone number, person to visit & reason for visit
- **Server-side validation** — required fields, minimum length checks & phone number format validation
- **Admin dashboard** — table view of all checked-in visitors, most recent first
- **JSON API endpoint** — `/api/visitors` returns all visitor records as JSON
- **Print-friendly admin view** — built-in print & refresh buttons

## Tech Stack

- **Backend:** Python 3 & Flask 2.3.2
- **Templating:** Jinja2 (via Flask's `render_template`)
- **Frontend:** HTML5 & CSS3 (no JavaScript framework)
- **Storage:** In-memory Python list (data resets on server restart)

## Project Structure

```
visitor_checkin_prototype/
├── app.py                 # Flask app & routes
├── requirements.txt        # Python dependencies
├── static/
│   └── styles.css          # Page styling
└── templates/
    ├── index.html           # Check-in form
    ├── success.html         # Check-in confirmation page
    └── admin.html           # Admin dashboard
```

## Routes

| Route | Method | Description |
|---|---|---|
| `/` | GET | Displays the check-in form |
| `/checkin` | POST | Validates & saves a visitor's details |
| `/admin` | GET | Displays the admin dashboard with all visitors |
| `/api/visitors` | GET | Returns all visitor records as JSON |

## Validation Rules

- **Full name** — required, minimum 2 characters
- **Phone number** — required, must be 10–15 digits (spaces & hyphens are stripped before checking, `+` is allowed)
- **Person to visit** — required (selected from a dropdown)
- **Reason for visit** — required, minimum 5 characters

If any rule fails, the form re-renders with the entered values kept & a list of error messages shown.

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

5. Open your browser & go to:
   - Check-in form: `http://localhost:5000/`
   - Admin dashboard: `http://localhost:5000/admin`

## Known Limitations (Prototype Stage)

- **No persistent storage** — all visitor data is held in memory & is lost when the server restarts. A database (e.g. SQLite) would be the next step.
- **No authentication** — the `/admin` route & `/api/visitors` endpoint are publicly accessible with no login protection.
- **No automated tests** — this build does not include a test suite.
- **Debug mode enabled** — `app.run(debug=True)` is set for development & should be turned off before any production deployment.

## Possible Future Improvements

- Replace in-memory storage with SQLite or another database
- Add admin login/authentication
- Add a check-out feature & visit duration tracking
- Add CSV/PDF export of visitor logs
- Add unit tests for the validation logic & routes

## Author

Angelo Puza — Full Stack Web & Software Development student, AIE
