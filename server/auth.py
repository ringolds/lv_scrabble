import sqlite3
import bcrypt

from server import db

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
        return {"type": "error", "message": "Username taken"}
    return {"type": "signup_ok", "user_id": cur.lastrowid}

def login(username, password):
    conn = db.get_connection()
    sql = "SELECT id, password FROM users WHERE username = ?"
    cur = conn.cursor()
    row = cur.execute(sql, (username,)).fetchone()
    if row and bcrypt.checkpw(password.encode(), row["password"].encode()):
        return {"type": "login_ok", "user_id": row["id"]}
    return {"type": "error", "message": "Password incorrect or username incorrect"}