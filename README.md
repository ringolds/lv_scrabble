# lv_scrabble
Pygame implementācija spēlei "Scrabble" latviešu valodā

<img width="849" height="838" alt="image" src="https://github.com/user-attachments/assets/763ea65d-3684-48ee-8ffe-affa8714fdbe" />

Projekta aptuvenais plāns failu ziņā 

lv_scrabble/
├── shared/
│   ├── __init__.py
│   ├── protocol.py         # message type names and JSON helpers
│   ├── rules.py           # word validation, scoring, tile placement checks
│   └── constants.py       # board size, letter values, bonus squares, colors
│
├── server/
│   ├── __init__.py
│   ├── main.py            # starts the websocket server, routes messages to handlers
│   ├── db.py              # sqlite connection, schema creation, low-level queries
│   ├── auth.py            # signup, login, password hashing, session tokens
│   ├── lobby.py           # list games, create game, join game
│   └── game.py            # apply a move: validate with rules, update db, build state messages
│
├── client/
│   ├── __init__.py
│   ├── main.py            # the unifying file: pygame init, main loop, switches screens
│   ├── config.json        # server address
│   ├── network.py         # websocket connection, background thread, inbox queue
│   ├── screens/
│   │   ├── login.py       # login/signup screen
│   │   ├── lobby.py       # game list, create game
│   │   └── game.py        # board view, rack, submit move
│   └── sprites/
│       ├── board.py       # Board and BoardTile classes 
|       ├── rack.py        # Rack for storing tiles (maybe not needed separately)
│       └── tile.py        # draggable letter tiles
│
└── requirements.txt       # pygame, websockets