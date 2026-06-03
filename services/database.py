import sqlite3
from config import DATABASE


def connect_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = connect_db()
    c = conn.cursor()

    # ── USERS ──────────────────────────────────────────────
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        username      TEXT UNIQUE COLLATE NOCASE,
        password      TEXT,
        phone         TEXT,
        full_name     TEXT,
        email         TEXT,
        bio           TEXT,
        photo         TEXT,
        auth_provider TEXT DEFAULT 'manual',
        is_logged_in  INTEGER DEFAULT 0
    )''')


def init_db_updates():
    conn = connect_db()
    c = conn.cursor()
    
    # Check if the 'dob' column already exists in the 'users' table
    c.execute("PRAGMA table_info(users)")
    columns = [row['name'] for row in c.fetchall()]
    
    if 'dob' not in columns:
        c.execute("ALTER TABLE users ADD COLUMN dob TEXT")
        conn.commit()
        print("Successfully added 'dob' column to users table.")
      
    

    # ── TASKS ──────────────────────────────────────────────
    c.execute('''CREATE TABLE IF NOT EXISTS tasks (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id    INTEGER NOT NULL,
        title      TEXT    NOT NULL,
        category   TEXT    DEFAULT 'Personal',
        priority   TEXT    DEFAULT 'Medium',
        due_date   TEXT,
        status     INTEGER DEFAULT 0,
        created_at TEXT    DEFAULT (datetime('now')),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')

    # ── HABITS ─────────────────────────────────────────────
    c.execute('''CREATE TABLE IF NOT EXISTS habits (
        id             INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id        INTEGER NOT NULL,
        name           TEXT    NOT NULL,
        repeat_type    TEXT    DEFAULT 'daily',
        custom_days    TEXT    DEFAULT '',
        streak         INTEGER DEFAULT 0,
        longest_streak INTEGER DEFAULT 0,
        last_marked    TEXT,
        created_at     TEXT    DEFAULT (datetime('now')),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')

    # ── HABIT MARKS ────────────────────────────────────────
    c.execute('''CREATE TABLE IF NOT EXISTS habit_marks (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        habit_id    INTEGER NOT NULL,
        user_id     INTEGER NOT NULL,
        marked_date TEXT    NOT NULL,
        UNIQUE(habit_id, marked_date),
        FOREIGN KEY(habit_id) REFERENCES habits(id)
    )''')

    # ── REMINDERS ──────────────────────────────────────────
    c.execute('''CREATE TABLE IF NOT EXISTS reminders (
        id                INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id           INTEGER NOT NULL,
        title             TEXT    NOT NULL,
        reminder_datetime TEXT    NOT NULL,
        category          TEXT    DEFAULT 'Personal',
        is_done           INTEGER DEFAULT 0,
        created_at        TEXT    DEFAULT (datetime('now')),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')

    conn.commit()
    conn.close()
    print("✅ Database ready")


# ═══════════════════════════════════════════════════════════
#  TASK FUNCTIONS
# ═══════════════════════════════════════════════════════════

def add_task(user_id, title, category='Personal', priority='Medium', due_date=None):
    conn = connect_db()
    c = conn.cursor()
    c.execute(
        'INSERT INTO tasks (user_id,title,category,priority,due_date) VALUES (?,?,?,?,?)',
        (user_id, title, category, priority, due_date or None)
    )
    tid = c.lastrowid
    conn.commit()
    conn.close()
    return tid


def get_tasks(user_id):
    conn = connect_db()
    c = conn.cursor()
    c.execute('SELECT * FROM tasks WHERE user_id=? ORDER BY created_at DESC', (user_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def update_task(task_id, user_id, title, category, priority, due_date):
    conn = connect_db()
    c = conn.cursor()
    c.execute(
        'UPDATE tasks SET title=?,category=?,priority=?,due_date=? WHERE id=? AND user_id=?',
        (title, category, priority, due_date or None, task_id, user_id)
    )
    conn.commit()
    conn.close()


def complete_task(task_id, user_id):
    conn = connect_db()
    c = conn.cursor()
    c.execute('UPDATE tasks SET status=1 WHERE id=? AND user_id=?', (task_id, user_id))
    conn.commit()
    conn.close()


def delete_task(task_id, user_id):
    conn = connect_db()
    c = conn.cursor()
    c.execute('DELETE FROM tasks WHERE id=? AND user_id=?', (task_id, user_id))
    conn.commit()
    conn.close()


# ═══════════════════════════════════════════════════════════
#  HABIT FUNCTIONS
# ═══════════════════════════════════════════════════════════

def add_habit(user_id, name, repeat_type='daily', custom_days=''):
    conn = connect_db()
    c = conn.cursor()
    c.execute(
        'INSERT INTO habits (user_id,name,repeat_type,custom_days) VALUES (?,?,?,?)',
        (user_id, name, repeat_type, custom_days)
    )
    hid = c.lastrowid
    conn.commit()
    conn.close()
    return hid


def get_habits(user_id):
    conn = connect_db()
    c = conn.cursor()
    c.execute('SELECT * FROM habits WHERE user_id=? ORDER BY created_at DESC', (user_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_habit_marks(habit_id):
    conn = connect_db()
    c = conn.cursor()
    c.execute(
        'SELECT marked_date FROM habit_marks WHERE habit_id=? ORDER BY marked_date DESC',
        (habit_id,)
    )
    marks = [r['marked_date'] for r in c.fetchall()]
    conn.close()
    return marks


def mark_habit_done(habit_id, user_id, today_iso):
    from datetime import date, timedelta
    conn = connect_db()
    c = conn.cursor()
    try:
        c.execute(
            'INSERT INTO habit_marks (habit_id,user_id,marked_date) VALUES (?,?,?)',
            (habit_id, user_id, today_iso)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return False  # already marked today

    # Recalculate streak
    c.execute(
        'SELECT marked_date FROM habit_marks WHERE habit_id=? ORDER BY marked_date DESC',
        (habit_id,)
    )
    marks = set(r['marked_date'] for r in c.fetchall())
    streak = 0
    day = date.today()
    while day.isoformat() in marks:
        streak += 1
        day -= timedelta(days=1)

    c.execute('SELECT longest_streak FROM habits WHERE id=?', (habit_id,))
    row = c.fetchone()
    longest = max(streak, row['longest_streak'] if row else 0)

    c.execute(
        'UPDATE habits SET streak=?,longest_streak=?,last_marked=? WHERE id=? AND user_id=?',
        (streak, longest, today_iso, habit_id, user_id)
    )
    conn.commit()
    conn.close()
    return True


def delete_habit(habit_id, user_id):
    conn = connect_db()
    c = conn.cursor()
    c.execute('DELETE FROM habit_marks WHERE habit_id=?', (habit_id,))
    c.execute('DELETE FROM habits WHERE id=? AND user_id=?', (habit_id, user_id))
    conn.commit()
    conn.close()


# ═══════════════════════════════════════════════════════════
#  REMINDER FUNCTIONS
# ═══════════════════════════════════════════════════════════

def add_reminder(user_id, title, reminder_datetime, category='Personal'):
    conn = connect_db()
    c = conn.cursor()
    c.execute(
        'INSERT INTO reminders (user_id,title,reminder_datetime,category) VALUES (?,?,?,?)',
        (user_id, title, reminder_datetime, category)
    )
    rid = c.lastrowid
    conn.commit()
    conn.close()
    return rid


def get_reminders(user_id):
    conn = connect_db()
    c = conn.cursor()
    c.execute(
        'SELECT * FROM reminders WHERE user_id=? ORDER BY reminder_datetime ASC',
        (user_id,)
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def update_reminder(reminder_id, user_id, title, reminder_datetime, category):
    conn = connect_db()
    c = conn.cursor()
    c.execute(
        'UPDATE reminders SET title=?,reminder_datetime=?,category=? WHERE id=? AND user_id=?',
        (title, reminder_datetime, category, reminder_id, user_id)
    )
    conn.commit()
    conn.close()


def delete_reminder(reminder_id, user_id):
    conn = connect_db()
    c = conn.cursor()
    c.execute('DELETE FROM reminders WHERE id=? AND user_id=?', (reminder_id, user_id))
    conn.commit()
    conn.close()


def done_reminder(reminder_id, user_id):
    conn = connect_db()
    c = conn.cursor()
    c.execute('UPDATE reminders SET is_done=1 WHERE id=? AND user_id=?', (reminder_id, user_id))
    conn.commit()
    conn.close()


# ═══════════════════════════════════════════════════════════
#  DASHBOARD STATS
# ═══════════════════════════════════════════════════════════

def get_dashboard_stats(user_id):
    from datetime import date, timedelta
    conn = connect_db()
    c = conn.cursor()

    c.execute('SELECT COUNT(*) FROM tasks WHERE user_id=?', (user_id,))
    total_tasks = c.fetchone()[0]

    c.execute('SELECT COUNT(*) FROM tasks WHERE user_id=? AND status=1', (user_id,))
    completed_tasks = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM tasks WHERE user_id=? AND status=0 AND due_date=date('now')", (user_id,))
    due_today = c.fetchone()[0]

    c.execute("""SELECT COUNT(*) FROM tasks
        WHERE user_id=? AND status=0
        AND due_date IS NOT NULL AND due_date!=''
        AND due_date < date('now')""", (user_id,))
    overdue = c.fetchone()[0]

    c.execute('SELECT COUNT(*) FROM habits WHERE user_id=?', (user_id,))
    total_habits = c.fetchone()[0]

    c.execute("""SELECT COUNT(DISTINCT h.id) FROM habits h
        JOIN habit_marks hm ON h.id=hm.habit_id
        WHERE h.user_id=? AND hm.marked_date=date('now')""", (user_id,))
    habits_today = c.fetchone()[0]

    c.execute('SELECT MAX(streak) FROM habits WHERE user_id=?', (user_id,))
    best_streak = c.fetchone()[0] or 0

    c.execute("""SELECT COUNT(*) FROM reminders
        WHERE user_id=? AND is_done=0
        AND reminder_datetime >= datetime('now')""", (user_id,))
    upcoming_reminders = c.fetchone()[0]

    # Weekly task completions (last 7 days)
    c.execute("""SELECT date(created_at) as day, COUNT(*) as cnt
        FROM tasks WHERE user_id=? AND status=1
        AND date(created_at) >= date('now','-6 days')
        GROUP BY day ORDER BY day""", (user_id,))
    weekly_map = {r['day']: r['cnt'] for r in c.fetchall()}

    # Top pending tasks
    c.execute("""SELECT title, priority, category FROM tasks
        WHERE user_id=? AND status=0
        ORDER BY CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END,
        due_date ASC LIMIT 5""", (user_id,))
    top_tasks = [dict(r) for r in c.fetchall()]

    # Upcoming reminders list
    c.execute("""SELECT title, reminder_datetime, category FROM reminders
        WHERE user_id=? AND is_done=0
        AND reminder_datetime >= datetime('now')
        ORDER BY reminder_datetime ASC LIMIT 5""", (user_id,))
    reminder_list = [dict(r) for r in c.fetchall()]

    conn.close()

    labels, values = [], []
    for i in range(6, -1, -1):
        d = (date.today() - timedelta(days=i)).isoformat()
        labels.append(d[5:])
        values.append(weekly_map.get(d, 0))

    rate = round(completed_tasks / total_tasks * 100) if total_tasks else 0
    habit_rate = round(habits_today / total_habits * 100) if total_habits else 0

    return {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'due_today': due_today,
        'overdue_tasks': overdue,
        'total_habits': total_habits,
        'habits_done_today': habits_today,
        'habit_rate': habit_rate,
        'best_streak': best_streak,
        'upcoming_reminders': upcoming_reminders,
        'weekly_labels': labels,
        'weekly_values': values,
        'top_tasks': top_tasks,
        'reminder_list': reminder_list,
        'completion_rate': rate,
    }