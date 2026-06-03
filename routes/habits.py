from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify
from functools import wraps
from datetime import date
from services.database import add_habit, get_habits, get_habit_marks, mark_habit_done, delete_habit

habit_bp = Blueprint('habit', __name__)


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Login required'}), 401
        return f(*args, **kwargs)
    return wrapper


@habit_bp.route('/habit')
def habit():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    return render_template('habit.html')


@habit_bp.route('/api/habits', methods=['GET'])
@login_required
def api_get_habits():
    habits = get_habits(session['user_id'])
    today = date.today().isoformat()
    for h in habits:
        marks = get_habit_marks(h['id'])
        h['marks'] = marks
        h['done_today'] = today in marks
    return jsonify({'success': True, 'habits': habits})


@habit_bp.route('/api/habits', methods=['POST'])
@login_required
def api_add_habit():
    d = request.get_json()
    name = (d.get('name') or '').strip()
    if not name:
        return jsonify({'success': False, 'error': 'Name required'}), 400
    repeat_type = d.get('repeat_type', 'daily')
    custom_days = ','.join(d.get('custom_days', []))
    hid = add_habit(session['user_id'], name, repeat_type, custom_days)
    return jsonify({'success': True, 'id': hid})


@habit_bp.route('/api/habits/<int:habit_id>/mark', methods=['POST'])
@login_required
def api_mark_habit(habit_id):
    today = date.today().isoformat()
    ok = mark_habit_done(habit_id, session['user_id'], today)
    if ok:
        return jsonify({'success': True})
    return jsonify({'success': False, 'error': 'Already marked today'}), 400


@habit_bp.route('/api/habits/<int:habit_id>', methods=['DELETE'])
@login_required
def api_delete_habit(habit_id):
    delete_habit(habit_id, session['user_id'])
    return jsonify({'success': True})