from server import db
from shared.constants import MESSAGE_TYPE, LETTERS
from shared.game_rules import check_move, score_move
import sqlite3
import json
import websockets
import random

def draw_tiles(game_id, user_id):
    conn = db.get_connection()
    player = conn.execute(
        "SELECT rack FROM game_players WHERE game_id = ? AND user_id = ?", (game_id, user_id),
    ).fetchone()
    game = conn.execute(
        "SELECT bag FROM games WHERE id = ?", (game_id,)
    ).fetchone()
    if player is None or game is None:
        return

    rack = json.loads(player["rack"]) if player["rack"] else []
    bag = json.loads(game["bag"])

    #paņem tik, cik vajag, lai būtu 7 kauliņi, vai tik, cik var paņemt
    amount = min(7 - len(rack), len(bag))

    for _ in range(amount):
        rack.append(bag.pop(random.randrange(len(bag))))

    conn.execute(
        "UPDATE game_players SET rack = ? WHERE game_id = ? AND user_id = ?",
        (json.dumps(rack), game_id, user_id),
    )
    conn.execute(
        "UPDATE games SET bag = ? WHERE id = ?",
        (json.dumps(bag), game_id),
    )

def get_state(game_id, user_id):
    conn = db.get_connection()
    game = conn.execute(
        "SELECT * FROM games WHERE id = ?", (game_id,)
    ).fetchone()
    if game is None:
        return {"type": MESSAGE_TYPE.ERROR, "message": "Spēle neeksistē"}

    players = conn.execute(
        """
        SELECT gp.user_id, gp.score, gp.rack, u.username
        FROM game_players gp
        JOIN users u ON u.id = gp.user_id
        WHERE gp.game_id = ?
        """,
        (game_id,),
    ).fetchall()
    me = next((p for p in players if p["user_id"] == user_id), None)
    opp = next((p for p in players if p["user_id"] != user_id), None)
    if me is None or opp is None:
        return {"type": MESSAGE_TYPE.ERROR, "message": "Spēlei nav pietiekams dalībnieku skaits"}

    return {
        "type": MESSAGE_TYPE.GAME_STATE,
        "game_id": game_id,
        "opp_id": opp["user_id"],
        "status": game["status"],
        "my_turn": game["turn_user_id"] == user_id,
        "board": json.loads(game["board"]),
        "rack": json.loads(me["rack"]) if me["rack"] else [],
        "bag_count": len(json.loads(game["bag"])),
        "my_name": me["username"],
        "my_score": me["score"],
        "opp_name": opp["username"],
        "opp_score": opp["score"],
    }

def handle_move(placed_tiles, game_id, user_id):
    conn = db.get_connection()
    with conn:
        conn.execute("BEGIN IMMEDIATE")

        game = conn.execute("SELECT * FROM games WHERE id = ?", (game_id,)).fetchone()
        if game is None or game["status"] == "finished":
            return {"type": MESSAGE_TYPE.ERROR, "message": "Spēle nav aktīva"}
        if game["turn_user_id"] != user_id:
            return {"type": MESSAGE_TYPE.ERROR, "message": "Nav tavs gājiens"}

        me = conn.execute(
            "SELECT rack FROM game_players WHERE game_id = ? AND user_id = ?",
            (game_id, user_id),
        ).fetchone()
        opp = conn.execute(
            "SELECT user_id, rack FROM game_players WHERE game_id = ? AND user_id <> ?",
            (game_id, user_id),
        ).fetchone()

        #Pārbauda, vai paņemtie burti ir iespējami un ir spēlētājam piešķirti
        left = json.loads(me["rack"])
        #Ja spēlētājs sāk gājienu ar mazāk par 7 kauliņiem, tas nozīmē, ka viņa iepriekšējā gājienā jau beidzās kauliņi
        ends_game = len(left) <7
        for t in placed_tiles:
            letter = t["letter"]
            if letter == "?" or letter.upper() not in LETTERS:
                return {"type": MESSAGE_TYPE.ERROR, "message": "Nederīgs burts"}
            needed = "?" if letter.islower() else letter
            if needed not in left:
                return {"type": MESSAGE_TYPE.ERROR, "message": "Kauliņa nav tavā rackā"}
            left.remove(needed)

        board = json.loads(game["board"])
        result = check_move(placed_tiles, board)
        if result["type"] != MESSAGE_TYPE.VALID_WORDS:
            return result

        points = score_move(result["words"], board)

        for t in placed_tiles:
            board[t["row"]][t["col"]] = t["letter"]

        # sākumā jāieraksta samazinātais rack, jo draw_tiles to lasa no db un vajag, lai draw_tiles nolasa deficītu
        conn.execute(
            "UPDATE game_players SET rack = ?, score = score + ? WHERE game_id = ? AND user_id = ?",
            (json.dumps(left), points, game_id, user_id),
        )
        draw_tiles(game_id, user_id)

        # Uzaicinātā spēlētāja pirmais gājiens nomaina statusu spēlei, lai spēļu sarakstā rādās pareizi
        status = game["status"]
        if status == "proposed" and user_id == game["player2_id"]:
            status = "active"
        if ends_game:
            status = "finished"

        conn.execute(
            "UPDATE games SET board = ?, turn_user_id = ?, status = ? WHERE id = ?",
            (json.dumps(board), opp["user_id"], status, game_id),
        )

    return get_state(game_id, user_id)