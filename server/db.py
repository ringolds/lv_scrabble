import sqlite3

DB = "scrabble.db"
connection = None

def get_connection():
    global connection
    if connection is None:
        connection = sqlite3.connect(DB)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        create_schema(connection)
    return connection

def close():
    global connection
    if connection is not None:
        connection.close()
        connection = None

def create_schema(connection):
    cursor = connection.cursor()
    sql_statements = [
        """CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );""",
        """CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY,
            player1_id INTEGER NOT NULL REFERENCES users(id),
            player2_id INTEGER NOT NULL REFERENCES users(id),
            turn_user_id INTEGER NOT NULL REFERENCES users(id),
            status TEXT NOT NULL,
            board TEXT NOT NULL,
            bag TEXT NOT NULL
        );""",
        """CREATE TABLE IF NOT EXISTS game_players (
            game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
            user_id INTEGER NOT NULL REFERENCES users(id),
            score INTEGER NOT NULL DEFAULT 0,
            rack TEXT,
            PRIMARY KEY (game_id, user_id)
        );"""
    ]
    for statement in sql_statements:
        cursor.execute(statement)

    connection.commit()

