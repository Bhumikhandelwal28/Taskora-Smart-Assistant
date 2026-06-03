from flask import Flask, render_template, session, redirect, url_for
import config
from services.database import init_db
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.task_manager import task_bp
from routes.habits import habit_bp
from routes.reminder import reminder_bp
from routes.profile import profile_bp

try:
    from routes.calendar import calendar_bp
    HAS_CALENDAR = True
except ImportError:
    HAS_CALENDAR = False

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# ── Register blueprints (each only ONCE) ─────
app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(task_bp)
app.register_blueprint(habit_bp)
app.register_blueprint(reminder_bp)
app.register_blueprint(profile_bp)

if HAS_CALENDAR:
    app.register_blueprint(calendar_bp)


@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard_bp.dashboard'))
    return render_template('index.html')


@app.route('/pomodoro')
def pomodoro():
    return render_template('pomodoro.html')


@app.route('/affirmation')
def affirmation():
    return render_template('affirmation.html')


@app.route('/talk_to_future')
def talk_to_future():
    return render_template('talk_to_future.html')


@app.route('/feedback')
def feedback():
    return render_template('feedback.html')


if __name__ == '__main__':
    init_db()
    app.run(debug=True)