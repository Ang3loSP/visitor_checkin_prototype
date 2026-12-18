"""Visitor Check-In System - Flask app.

Prototype scope: single file. SQLite (stdlib) for storage, one shared admin
password over session login, hand-rolled CSRF tokens, and an in-process
per-IP rate limiter. Run `python app.py` and open http://localhost:5000.
"""
import os
import re
import secrets
import sqlite3
import time
from collections import defaultdict
from datetime import datetime, timedelta
from functools import wraps
from pathlib import Path

from flask import (Flask, abort, jsonify, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
if not os.environ.get('SECRET_KEY'):
    import warnings
    warnings.warn(
        'SECRET_KEY not set — sessions will not survive restarts. '
        'Set SECRET_KEY for production.',
        RuntimeWarning,
        stacklevel=1,
    )
app.config.update(
    ADMIN_PASSWORD=os.environ.get('ADMIN_PASSWORD', 'admin'),
    DATABASE=os.environ.get('VISITOR_DB', str(Path(app.root_path) / 'visitors.db')),
    RATE_LIMIT_ENABLED=os.environ.get('RATE_LIMIT_ENABLED', '1') == '1',
    PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=False,  # Set to True behind HTTPS
)
ADMIN_HASH = generate_password_hash(app.config['ADMIN_PASSWORD'])

STAFF = ['John Smith', 'Sarah Johnson', 'Mike Brown', 'Emma Wilson']


# --- Database ---------------------------------------------------------------

def get_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    try:
        conn.execute(
            'CREATE TABLE IF NOT EXISTS visitors ('
            '  id INTEGER PRIMARY KEY AUTOINCREMENT,'
            '  full_name TEXT NOT NULL,'
            '  phone_number TEXT NOT NULL,'
            '  person_to_visit TEXT NOT NULL,'
            '  reason_for_visit TEXT NOT NULL,'
            '  check_in_time TEXT NOT NULL'
            ')'
        )
        conn.commit()
    finally:
        conn.close()


def query(sql, args=()):
    conn = get_db()
    try:
        cur = conn.execute(sql, args)
        if sql.lstrip().upper().startswith('SELECT'):
            return cur.fetchall()
        conn.commit()
        return cur.lastrowid
    except sqlite3.Error as exc:
        conn.rollback()
        raise RuntimeError(f'Database error: {exc}') from exc
    finally:
        conn.close()


# --- Validation (pure, unit-testable) ---------------------------------------

def validate_checkin(form):
    """Return (errors, cleaned) where errors maps field name -> message."""
    errors = {}
    full_name = form.get('full_name', '').strip()
    phone_number = form.get('phone_number', '').strip()
    person_to_visit = form.get('person_to_visit', '').strip()
    other_person = form.get('other_person', '').strip()
    reason_for_visit = form.get('reason_for_visit', '').strip()

    if not full_name:
        errors['full_name'] = 'Full name is required'
    elif not 2 <= len(full_name) <= 100:
        errors['full_name'] = 'Full name must be between 2 and 100 characters'

    if not phone_number:
        errors['phone_number'] = 'Phone number is required'
    else:
        phone_number = phone_number.replace(' ', '').replace('-', '').replace('.', '')
        if not re.match(r'^\+?[0-9]{10,15}$', phone_number):
            errors['phone_number'] = 'Please enter a valid phone number (10-15 digits)'

    if not person_to_visit:
        errors['person_to_visit'] = 'Person to visit is required'
    elif person_to_visit == 'Other':
        if not other_person:
            errors['person_to_visit'] = 'Please specify the person you are visiting'
        elif not 2 <= len(other_person) <= 100:
            errors['person_to_visit'] = 'Person to visit must be between 2 and 100 characters'
        else:
            person_to_visit = other_person

    if not reason_for_visit:
        errors['reason_for_visit'] = 'Reason for visit is required'
    elif not 5 <= len(reason_for_visit) <= 1000:
        errors['reason_for_visit'] = 'Please provide a reason between 5 and 1000 characters'

    return errors, {
        'full_name': full_name,
        'phone_number': phone_number,
        'person_to_visit': person_to_visit,
        'reason_for_visit': reason_for_visit,
    }


# --- Security helpers -------------------------------------------------------

def get_csrf_token():
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(16)
    return session['csrf_token']


def validate_csrf(form):
    token = form.get('csrf_token', '')
    return 'csrf_token' in session and secrets.compare_digest(session['csrf_token'], token)


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login', next=request.path))
        return fn(*args, **kwargs)
    return wrapper


# ponytail: per-process in-memory rate log; switch to a shared store
# (Redis/DB table) if this ever runs multi-worker or behind a proxy.
_hitlog = defaultdict(list)


def rate_limit(limit=6, window=60):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if app.config['RATE_LIMIT_ENABLED']:
                now = time.time()
                ip = request.headers.get('X-Forwarded-For', request.remote_addr)
                if ',' in ip:
                    ip = ip.split(',')[0].strip()
                _hitlog[ip] = [t for t in _hitlog[ip] if now - t < window]
                if len(_hitlog[ip]) >= limit:
                    abort(429)
                _hitlog[ip].append(now)
            return fn(*args, **kwargs)
        return wrapper
    return decorator


@app.after_request
def security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Referrer-Policy'] = 'no-referrer'
    return response


@app.template_filter('mask_phone')
def mask_phone(number):
    digits = ''.join(c for c in str(number) if c.isdigit())
    if len(digits) < 4:
        return number
    return '***-***-' + digits[-4:]


# --- Routes -----------------------------------------------------------------

@app.route('/')
def index():
    return render_template('index.html', staff=STAFF, csrf_token=get_csrf_token())


@app.route('/checkin', methods=['POST'])
@rate_limit()
def checkin():
    if not validate_csrf(request.form):
        abort(400)
    errors, cleaned = validate_checkin(request.form)
    if errors:
        return render_template(
            'index.html', staff=STAFF, csrf_token=get_csrf_token(),
            errors=errors, form_data=request.form
        )
    cleaned['check_in_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    visitor_id = query(
        'INSERT INTO visitors (full_name, phone_number, person_to_visit,'
        ' reason_for_visit, check_in_time) VALUES (?, ?, ?, ?, ?)',
        (cleaned['full_name'], cleaned['phone_number'], cleaned['person_to_visit'],
         cleaned['reason_for_visit'], cleaned['check_in_time']),
    )
    return redirect(url_for('success', visitor_id=visitor_id))


@app.route('/success/<int:visitor_id>')
def success(visitor_id):
    rows = query('SELECT * FROM visitors WHERE id = ?', (visitor_id,))
    if not rows:
        abort(404)
    return render_template('success.html', visitor=dict(rows[0]))


@app.route('/admin')
@login_required
def admin():
    rows = query('SELECT * FROM visitors ORDER BY id DESC')
    return render_template('admin.html', visitors=[dict(r) for r in rows])


@app.route('/api/visitors')
@login_required
def api_visitors():
    rows = query('SELECT * FROM visitors ORDER BY id DESC')
    return jsonify([dict(r) for r in rows])


@app.route('/login', methods=['GET', 'POST'])
@rate_limit()
def login():
    error = None
    if request.method == 'POST':
        if not validate_csrf(request.form):
            abort(400)
        if check_password_hash(ADMIN_HASH, request.form.get('password', '')):
            session.permanent = True
            session['logged_in'] = True
            next_url = request.args.get('next') or url_for('admin')
            if not next_url.startswith('/'):
                next_url = url_for('admin')
            return redirect(next_url)
        error = 'Invalid password'
    return render_template('login.html', csrf_token=get_csrf_token(), error=error)


@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))


init_db()

if __name__ == '__main__':
    app.run(
        debug=os.environ.get('FLASK_DEBUG', '0') == '1',
        host=os.environ.get('FLASK_HOST', '127.0.0.1'),
        port=int(os.environ.get('FLASK_PORT') or os.environ.get('PORT') or '5000'),
    )