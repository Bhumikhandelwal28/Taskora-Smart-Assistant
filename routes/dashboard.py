from flask import Blueprint, render_template, session, redirect, url_for
import datetime
from services.database import get_dashboard_stats

dashboard_bp = Blueprint("dashboard_bp", __name__)


@dashboard_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    now = datetime.datetime.now()
    hour = now.hour
    if 5 <= hour < 12:
        greeting = "Good Morning"
    elif 12 <= hour < 17:
        greeting = "Good Afternoon"
    elif 17 <= hour < 21:
        greeting = "Good Evening"
    else:
        greeting = "Good Night"

    stats = get_dashboard_stats(session['user_id'])

    return render_template('dashboard.html',
                           greeting=greeting,
                           current_date=now.strftime("%A, %B %d"),
                           username=session.get('username', 'User'),
                           stats=stats)