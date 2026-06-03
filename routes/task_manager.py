from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify
from functools import wraps
from services.database import add_task, get_tasks, update_task, complete_task, delete_task

task_bp = Blueprint('task', __name__)


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Login required'}), 401
        return f(*args, **kwargs)
    return wrapper


@task_bp.route('/task_manager')
def task_manager():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    return render_template('task_manager.html')


@task_bp.route('/api/tasks', methods=['GET'])
@login_required
def api_get_tasks():
    return jsonify({'success': True, 'tasks': get_tasks(session['user_id'])})


@task_bp.route('/api/tasks', methods=['POST'])
@login_required
def api_add_task():
    d = request.get_json()
    title = (d.get('title') or '').strip()
    if not title:
        return jsonify({'success': False, 'error': 'Title required'}), 400
    tid = add_task(session['user_id'], title,
                   d.get('category', 'Personal'),
                   d.get('priority', 'Medium'),
                   d.get('due_date') or None)
    return jsonify({'success': True, 'id': tid})


@task_bp.route('/api/tasks/<int:task_id>', methods=['PUT'])
@login_required
def api_update_task(task_id):
    d = request.get_json()
    title = (d.get('title') or '').strip()
    if not title:
        return jsonify({'success': False, 'error': 'Title required'}), 400
    update_task(task_id, session['user_id'], title,
                d.get('category', 'Personal'),
                d.get('priority', 'Medium'),
                d.get('due_date') or None)
    return jsonify({'success': True})


@task_bp.route('/api/tasks/<int:task_id>/complete', methods=['POST'])
@login_required
def api_complete_task(task_id):
    complete_task(task_id, session['user_id'])
    return jsonify({'success': True})


@task_bp.route('/api/tasks/<int:task_id>', methods=['DELETE'])
@login_required
def api_delete_task(task_id):
    delete_task(task_id, session['user_id'])
    return jsonify({'success': True})