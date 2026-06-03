from flask import Blueprint,render_template

calendar_bp = Blueprint("calendar_bp",__name__)

@calendar_bp.route('/calendar')
def calendar():
    return render_template('calendar.html') 