import asyncio
import json
import websockets
from shared.constants import MESSAGE_TYPE 

from server import auth, db, lobby, game

async def handle_client(websocket):
    # New connection is not authenticated yet so user_id is None 
    session = {"user_id": None}
    try:
        async for message in websocket:
            message = json.loads(message)
            reply = await route(message, session, websocket)
            if reply is not None:
                await websocket.send(json.dumps(reply))
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        lobby.unregister(websocket)

async def route(message, session, websocket):
    msg_type = message.get("type")
    if msg_type == MESSAGE_TYPE.SIGNUP:
        reply = auth.signup(message["username"], message["password"])
        if reply["type"] == MESSAGE_TYPE.SIGNUP_OK:
            session["user_id"] = reply["user_id"]
            lobby.register(reply["user_id"], websocket)
        return reply
    elif msg_type == MESSAGE_TYPE.LOGIN:
        reply = auth.login(message["username"], message["password"])
        if reply["type"] == MESSAGE_TYPE.LOGIN_OK:
            session["user_id"] = reply["user_id"]
            lobby.register(reply["user_id"], websocket)
        return reply
    elif session.get("user_id") is None:
        return {"type": MESSAGE_TYPE.ERROR, "message": "Pieslēdzieties pirms veicat darbību"}
    elif msg_type == MESSAGE_TYPE.AVAILABLE_GAMES:
        return lobby.available_games(session["user_id"])
    elif msg_type == MESSAGE_TYPE.CREATE_GAME:
        print("game creation tried")
        reply = lobby.create_game(session["user_id"], message["opponent"])
        if reply["type"] == MESSAGE_TYPE.GAME_CREATED:
            await lobby.notify(reply["opponent_id"], {"type": MESSAGE_TYPE.GAME_LIST_CHANGED})
        return reply
    elif msg_type == MESSAGE_TYPE.MAKE_MOVE:
        reply = game.handle_move(message["placed_tiles"], message["game_id"], session["user_id"])
        if reply["type"] == MESSAGE_TYPE.GAME_STATE:
            await lobby.notify(reply["opp_id"], game.get_state(reply["game_id"], reply["opp_id"]))
            await lobby.notify(reply["opp_id"], {"type": MESSAGE_TYPE.GAME_LIST_CHANGED})
            return reply
        else:
            return {"type": MESSAGE_TYPE.ERROR, "message": "Nederīgs gājiens"}
    elif msg_type == MESSAGE_TYPE.GET_GAME_STATE:
        return game.get_state(message["game_id"], session["user_id"])
    else:
        return {"type": MESSAGE_TYPE.ERROR, "message": "Nezināms pieprasījums"}


# Main function to start the WebSocket server
async def main():
    try:
        server = await websockets.serve(handle_client, "0.0.0.0", 17777)
        await server.wait_closed()
    finally:
        #close database connection when server stops
        db.close()

# Run the server
if __name__ == "__main__":
    asyncio.run(main())