import asyncio
import json
import websockets
from shared.constants import MESSAGE_TYPE 

from server import auth, db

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
        pass

async def route(message, session, websocket):
    msg_type = message.get("type")
    if msg_type == MESSAGE_TYPE.SIGNUP:
        return auth.signup(message["username"], message["password"])
    if msg_type == MESSAGE_TYPE.LOGIN:
        login_result = auth.login(message["username"], message["password"])
        if login_result["type"] == MESSAGE_TYPE.LOGIN_OK:
            session["user_id"] = login_result["user_id"]
        return login_result
    if msg_type == MESSAGE_TYPE.AVAILABLE_GAMES:
        pass
    else:
        return None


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