"""Tests for the visitor check-in app.

Run from the project root:
    python -m unittest -v
"""
import os
import re
import sqlite3
import tempfile
import unittest

os.environ['ADMIN_PASSWORD'] = 'testpass'
os.environ['RATE_LIMIT_ENABLED'] = '0'

from app import app, init_db, validate_checkin

CSRF_RE = re.compile(r'name="csrf_token" value="([^"]+)"')


def _valid_data(**overrides):
    data = {
        'full_name': 'Jane Doe',
        'phone_number': '082 123 4567',
        'person_to_visit': 'John Smith',
        'reason_for_visit': 'Job interview',
    }
    data.update(overrides)
    return data


class ValidationTests(unittest.TestCase):
    def test_valid_submission(self):
        errors, cleaned = validate_checkin(_valid_data())
        self.assertEqual(errors, {})
        self.assertEqual(cleaned['phone_number'], '0821234567')

    def test_missing_required_fields(self):
        errors, _ = validate_checkin({})
        self.assertEqual(
            errors,
            {
                'full_name': 'Full name is required',
                'phone_number': 'Phone number is required',
                'person_to_visit': 'Person to visit is required',
                'reason_for_visit': 'Reason for visit is required',
            },
        )

    def test_minimum_lengths(self):
        errors, _ = validate_checkin(_valid_data(full_name='A', reason_for_visit='abc'))
        self.assertEqual(errors['full_name'], 'Full name must be between 2 and 100 characters')
        self.assertEqual(errors['reason_for_visit'], 'Please provide a reason between 5 and 1000 characters')

    def test_invalid_phone(self):
        errors, _ = validate_checkin(_valid_data(phone_number='12345'))
        self.assertEqual(errors['phone_number'], 'Please enter a valid phone number (10-15 digits)')

    def test_other_person_requires_name(self):
        errors, _ = validate_checkin(_valid_data(person_to_visit='Other'))
        self.assertEqual(errors['person_to_visit'], 'Please specify the person you are visiting')

    def test_other_person_is_used(self):
        errors, cleaned = validate_checkin(
            _valid_data(person_to_visit='Other', other_person='Dr. Reyes'))
        self.assertEqual(errors, {})
        self.assertEqual(cleaned['person_to_visit'], 'Dr. Reyes')


class RouteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self._db_path = tmp.name
        tmp.close()
        app.config.update(TESTING=True, DATABASE=self._db_path)
        init_db()
        self.client = app.test_client()

    def tearDown(self):
        os.unlink(self._db_path)

    def row_count(self):
        conn = sqlite3.connect(self._db_path)
        try:
            return conn.execute('SELECT COUNT(*) FROM visitors').fetchone()[0]
        finally:
            conn.close()

    def csrf(self, path='/'):
        page = self.client.get(path).get_data(as_text=True)
        match = CSRF_RE.search(page)
        self.assertIsNotNone(match, 'csrf token missing from form')
        return match.group(1)

    def post_checkin(self, **overrides):
        data = _valid_data(**overrides)
        data.update({'csrf_token': self.csrf()})
        return self.client.post('/checkin', data=data)

    def login(self):
        page = self.client.get('/login').get_data(as_text=True)
        token = CSRF_RE.search(page).group(1)
        return self.client.post('/login', data={'password': 'testpass', 'csrf_token': token})

    # --- Check-in flow ------------------------------------------------------

    def test_index_renders_form(self):
        r = self.client.get('/')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Visitor Check-In', r.data)
        self.assertIn(b'csrf_token', r.data)
        self.assertEqual(self.row_count(), 0)

    def test_valid_checkin_redirects_and_persists(self):
        r = self.post_checkin()
        self.assertEqual(r.status_code, 302)
        self.assertIn('/success/1', r.headers['Location'])
        self.assertEqual(self.row_count(), 1)

    def test_valid_checkin_success_page(self):
        r = self.post_checkin()
        page = self.client.get(r.headers['Location'])
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'Jane Doe', page.data)
        self.assertIn(b'***-***-4567', page.data)

    def test_invalid_checkin_shows_errors_and_saves_nothing(self):
        r = self.post_checkin(reason_for_visit='')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Reason for visit is required', r.data)
        self.assertEqual(self.row_count(), 0)

    def test_checkin_other_person_saved(self):
        r = self.post_checkin(person_to_visit='Other', other_person='Dr. Reyes')
        self.assertEqual(r.status_code, 302)
        page = self.client.get(r.headers['Location'])
        self.assertIn(b'Dr. Reyes', page.data)

    def test_bad_csrf_rejected(self):
        r = self.client.post('/checkin', data=_valid_data(csrf_token='wrong-token'))
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.row_count(), 0)

    def test_unknown_success_id_404s(self):
        r = self.client.get('/success/999')
        self.assertEqual(r.status_code, 404)

    def test_admin_orders_newest_first(self):
        self.post_checkin(full_name='First Person')
        self.post_checkin(full_name='Second Person')
        self.login()
        page = self.client.get('/admin').get_data(as_text=True)
        self.assertLess(page.index('Second Person'), page.index('First Person'))

    # --- Auth ---------------------------------------------------------------

    def test_admin_requires_login(self):
        r = self.client.get('/admin')
        self.assertEqual(r.status_code, 302)
        self.assertIn('/login', r.headers['Location'])

    def test_api_requires_login(self):
        r = self.client.get('/api/visitors')
        self.assertEqual(r.status_code, 302)
        self.assertIn('/login', r.headers['Location'])

    def test_wrong_password_rejected(self):
        page = self.client.get('/login').get_data(as_text=True)
        token = CSRF_RE.search(page).group(1)
        r = self.client.post('/login', data={'password': 'nope', 'csrf_token': token})
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Invalid password', r.data)

    def test_login_flow_unlocks_admin_and_api(self):
        r = self.login()
        self.assertEqual(r.status_code, 302)
        self.assertTrue(self.client.get('/admin').status_code == 200)
        api = self.client.get('/api/visitors')
        self.assertEqual(api.status_code, 200)
        self.assertEqual(api.get_json(), [])

    def test_logout_blocks_again(self):
        self.login()
        self.assertTrue(self.client.get('/admin').status_code == 200)
        self.client.get('/logout')
        self.assertEqual(self.client.get('/admin').status_code, 302)


if __name__ == '__main__':
    unittest.main()