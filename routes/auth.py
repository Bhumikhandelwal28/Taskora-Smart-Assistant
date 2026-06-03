from flask import Blueprint, render_template, request, redirect, url_for, flash, session
import bcrypt
import sqlite3
from config import DATABASE

auth_bp = Blueprint("auth", __name__)


def connect_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# ── REGISTER ──────────────────────────────────────────────
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        phone = request.form['phone']

        if not username or not password or not confirm_password or not phone:
            flash("All fields are required", "error")
            return redirect(url_for('auth.register'))

        if password != confirm_password:
            flash("Passwords do not match", "error")
            return redirect(url_for('auth.register'))

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username=?", (username,))
        if cursor.fetchone():
            conn.close()
            flash("Username already taken", "error")
            return redirect(url_for('auth.register'))

        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute(
            "INSERT INTO users (username, password, phone) VALUES (?,?,?)",
            (username, hashed_pw, phone)
        )
        conn.commit()
        conn.close()

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for('auth.login'))

    return render_template('register.html')


# ── LOGIN ─────────────────────────────────────────────────
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        if not username or not password:
            flash("All fields are required", "error")
            return redirect(url_for('auth.login'))

        conn = connect_db()
        cursor = conn.cursor()
        # ✅ Fetch id AND password
        cursor.execute("SELECT id, password FROM users WHERE username=?", (username,))
        user = cursor.fetchone()
        conn.close()

        if not user:
            flash("Invalid username or password", "error")
            return redirect(url_for('auth.login'))

        if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
            # ✅ Set BOTH — this is what was missing
            session['user_id'] = user['id']
            session['username'] = username
            return redirect(url_for('dashboard_bp.dashboard'))
        else:
            flash("Invalid username or password", "error")
            return redirect(url_for('auth.login'))

    return render_template('login.html')


# ── LOGOUT ────────────────────────────────────────────────
@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for('auth.login'))