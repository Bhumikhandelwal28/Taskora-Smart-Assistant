from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify
from functools import wraps
from services.database import add_reminder, get_reminders, update_reminder, delete_reminder, done_reminder

reminder_bp = Blueprint('reminder', __name__)


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Login required'}), 401
        return f(*args, **kwargs)
    return wrapper


@reminder_bp.route('/reminder')
def reminder():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    return render_template('reminder.html')


@reminder_bp.route('/api/reminders', methods=['GET'])
@login_required
def api_get_reminders():
    return jsonify({'success': True, 'reminders': get_reminders(session['user_id'])})


@reminder_bp.route('/api/reminders', methods=['POST'])
@login_required
def api_add_reminder():
    d = request.get_json()
    title = (d.get('title') or '').strip()
    dt = (d.get('reminder_datetime') or '').strip()
    if not title or not dt:
        return jsonify({'success': False, 'error': 'Title and datetime required'}), 400
    rid = add_reminder(session['user_id'], title, dt, d.get('category', 'Personal'))
    return jsonify({'success': True, 'id': rid})


@reminder_bp.route('/api/reminders/<int:rid>', methods=['PUT'])
@login_required
def api_update_reminder(rid):
    d = request.get_json()
    title = (d.get('title') or '').strip()
    dt = (d.get('reminder_datetime') or '').strip()
    if not title or not dt:
        return jsonify({'success': False, 'error': 'Title and datetime required'}), 400
    update_reminder(rid, session['user_id'], title, dt, d.get('category', 'Personal'))
    return jsonify({'success': True})


@reminder_bp.route('/api/reminders/<int:rid>', methods=['DELETE'])
@login_required
def api_delete_reminder(rid):
    delete_reminder(rid, session['user_id'])
    return jsonify({'success': True})


@reminder_bp.route('/api/reminders/<int:rid>/done', methods=['POST'])
@login_required
def api_done_reminder(rid):
    done_reminder(rid, session['user_id'])
    return jsonify({'success': True})