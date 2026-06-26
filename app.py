from flask import Flask, render_template, request, redirect, url_for, jsonify  # type: ignore[import]
from datetime import datetime
import re

app = Flask(__name__)

# In-memory storage (upgrade to SQLite later)
visitors = []

@app.route('/')
def index():
    """Home page - Check-in form"""
    return render_template('index.html')

@app.route('/checkin', methods=['POST'])
def checkin():
    """Handle form submission with validation"""
    # Get form data
    full_name = request.form.get('full_name', '').strip()
    phone_number = request.form.get('phone_number', '').strip()
    person_to_visit = request.form.get('person_to_visit', '').strip()
    reason_for_visit = request.form.get('reason_for_visit', '').strip()
    
    # Validation
    errors = []
    
    # Required fields
    if not full_name:
        errors.append('Full name is required')
    elif len(full_name) < 2:
        errors.append('Full name must be at least 2 characters')
    
    if not phone_number:
        errors.append('Phone number is required')
    elif not re.match(r'^\+?[0-9]{10,15}$', phone_number.replace(' ', '').replace('-', '')):
        errors.append('Please enter a valid phone number (10-15 digits)')
    
    if not person_to_visit:
        errors.append('Person to visit is required')
    
    if not reason_for_visit:
        errors.append('Reason for visit is required')
    elif len(reason_for_visit) < 5:
        errors.append('Please provide a more detailed reason (at least 5 characters)')
    
    if errors:
        return render_template('index.html', errors=errors, form_data=request.form)
    
    # Save visitor data
    visitor = {
        'id': len(visitors) + 1,
        'full_name': full_name,
        'phone_number': phone_number,
        'person_to_visit': person_to_visit,
        'reason_for_visit': reason_for_visit,
        'check_in_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'checked_in'
    }
    visitors.append(visitor)
    
    return render_template('success.html', visitor=visitor)

@app.route('/admin')
def admin():
    """Admin dashboard - View visitor logs"""
    return render_template('admin.html', visitors=visitors)

@app.route('/api/visitors')
def api_visitors():
    """API endpoint for visitor data"""
    return jsonify(visitors)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)