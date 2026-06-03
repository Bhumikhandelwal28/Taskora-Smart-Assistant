import bcrypt
from .database import connect_db

def register_user(username,password,phone):
    hashed_pw = bcrypt.hashpw(password.encode('utf-8'),bcrypt.gensalt())
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (username,password,phone) VALUES(?,?,?)",
                    (username,hashed_pw,phone))
    conn.commit()
    conn.close()


def get_user_password(username):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM users WHERE username = ?",(username,)) 
    user = cursor.fetchone()
    conn.close()
    return user                   
