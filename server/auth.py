import sqlite3
import bcrypt

from server import db
from shared.constants import MESSAGE_TYPE

def signup(username, password):
    conn = db.get_connection()
    try:
        sql = "INSERT INTO users(username, password) VALUES(?,?)"
        cur = conn.cursor()
        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        cur.execute(sql, (username, password_hash))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.rollback()
        return {"type": MESSAGE_TYPE.ERROR, "message": "Lietotājvārds aizņemts"}
    return {"type": MESSAGE_TYPE.SIGNUP_OK, "user_id": cur.lastrowid}

def login(username, password):
    conn = db.get_connection()
    sql = "SELECT id, password FROM users WHERE username = ?"
    cur = conn.cursor()
    row = cur.execute(sql, (username,)).fetchone()
    if row and bcrypt.checkpw(password.encode(), row["password"].encode()):
        return {"type": MESSAGE_TYPE.LOGIN_OK, "user_id": row["id"]}
    return {"type": MESSAGE_TYPE.ERROR, "message": "Lietotājvārds vai parole nav pareiza"}