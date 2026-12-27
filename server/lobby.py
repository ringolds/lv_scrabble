from server import db
from shared.constants import MESSAGE_TYPE, empty_letter_grid, new_bag
from server.game import draw_tiles
import sqlite3
import json
import websockets

online = {}

def register(user_id, websocket):
    online[user_id] = websocket

def unregister(websocket):
    for uid, ws in list(online.items()):
        if ws is websocket:
            del online[uid]

async def notify(user_id, msg):
    ws = online.get(user_id)
    if ws is not None:
        try:
            await ws.send(json.dumps(msg))
        except websockets.exceptions.ConnectionClosed:
            online.pop(user_id, None)

def available_games(user_id):
    conn = db.get_connection()
    sql = """SELECT g.id AS game_id, g.status AS status, g.player1_id AS creator_id, g.turn_user_id AS turn_user_id, u.username AS opponent FROM games AS g 
    JOIN users u ON u.id = CASE WHEN g.player1_id = ? THEN g.player2_id ELSE g.player1_id END 
    WHERE (g.player1_id = ? OR g.player2_id = ?) AND g.status IN ('active', 'proposed')"""
    cur = conn.cursor()
    rows = cur.execute(sql, (user_id, user_id, user_id)).fetchall()

    games = [
        {
            "game_id": r["game_id"],
            "opponent": r["opponent"],
            "status": r["status"],
            "is_creator": r["creator_id"] == user_id,
            "your_turn": r["turn_user_id"] == user_id,
        }
        for r in rows
    ]

    if len(games) >0:
        return {"type": MESSAGE_TYPE.GAME_LIST_OK, "games": games}
    else:
        return {"type": MESSAGE_TYPE.GAME_LIST_EMPTY, "games": []}

def create_game(creator_id, opponent_username):
    conn = db.get_connection()
    row = conn.execute(
        "SELECT id FROM users WHERE username = ?",
        (opponent_username,),
    ).fetchone()
    if row is None:
        return {"type": MESSAGE_TYPE.ERROR, "message": "Lietotājs neeksistē"}
    opponent_id = row["id"]
    if opponent_id == creator_id:
        return {"type": MESSAGE_TYPE.ERROR, "message": "Nedrīkst izveidot spēli are sevi"}
    try:
        cur = conn.execute(
            """
            INSERT INTO games (player1_id, player2_id, turn_user_id, status, board, bag)
            VALUES (?, ?, ?, 'proposed', ?, ?)
            """,
            (creator_id, opponent_id, creator_id, json.dumps(empty_letter_grid()), json.dumps(new_bag())),
        )
        game_id = cur.lastrowid
        conn.execute(
            "INSERT INTO game_players (game_id, user_id) VALUES (?, ?), (?, ?)",
            (game_id, creator_id, game_id, opponent_id),
        )
        draw_tiles(game_id, creator_id)
        draw_tiles(game_id, opponent_id)
        conn.commit()
    except sqlite3.IntegrityError:
        conn.rollback()
        return {"type": MESSAGE_TYPE.ERROR, "message": "Nevar izveidot spēli"}
    return {"type": MESSAGE_TYPE.GAME_CREATED, "game_id": game_id, "opponent_id": opponent_id}