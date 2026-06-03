from flask import Blueprint, render_template, request, session, redirect, url_for, flash
import sqlite3
import os
from config import DATABASE

profile_bp = Blueprint('profile_bp', __name__)


def connect_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def login_required_redirect(f):
    from functools import wraps
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return wrapper


@profile_bp.route('/profile')
@login_required_redirect
def profile():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id=?", (session['user_id'],))
    user = cursor.fetchone()
    conn.close()
    if not user:
        return redirect(url_for('auth.login'))
    return render_template('profile.html', user=user)


@profile_bp.route('/profile/update', methods=['POST'])
@login_required_redirect
def update_profile():
    full_name      = request.form.get('full_name', '').strip()
    email          = request.form.get('email', '').strip()
    dob            = request.form.get('dob', '').strip()
    bio            = request.form.get('bio', '').strip()
    remove_photo   = request.form.get('remove_photo', '0')
    existing_photo = request.form.get('existing_photo', '').strip()

    # Fallback to the current photo path passed by JS hidden field
    photo_path = existing_photo 

    if remove_photo == '1':
        photo_path = ''

    photo_file = request.files.get('photo_file')
    
    # CRITICAL: Only update the path if a brand new file was actually uploaded
    if photo_file and photo_file.filename != '':
        upload_folder = os.path.join('static', 'uploads')
        os.makedirs(upload_folder, exist_ok=True)
        
        filename = f"user_{session['user_id']}_{photo_file.filename}"
        save_path = os.path.join(upload_folder, filename)
        photo_file.save(save_path)
        
        # Save it with the 'static/' prefix cleanly
        photo_path = f"static/uploads/{filename}"

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE users
        SET full_name=?, email=?, dob=?, bio=?, photo=?
        WHERE id=?
    """, (full_name, email, dob, bio, photo_path, session['user_id']))
    conn.commit()
    conn.close()

    flash("Profile updated successfully!", "success")
    return redirect(url_for('profile_bp.profile'))