from enum import Enum

COLORS = {
    "white": (255, 255, 255),
    "black": (0, 0, 0),
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
    "yellow": (255, 255, 0),
    "light blue": (173, 216, 230),
    "light red": (255, 102, 102),
    "light green": (144, 238, 144),
    "light yellow": (255, 255, 144),
    "cyan": (15, 217, 166)
}

SCREEN_WIDTH = 1980
SCREEN_HEIGHT = 1080
BOARD_WIDTH = 760
BOARD_TILE_WIDTH = 50
GAMES_PER_PAGE = 5

class MESSAGE_TYPE(str, Enum):
    SIGNUP = "signup"
    LOGIN = "login"
    LOGIN_OK = "login_ok"
    SIGNUP_OK = "signup_ok"
    ERROR = "error"
    AVAILABLE_GAMES = "available_games"
    GAME_LIST_OK = "game_list_ok"
    GAME_LIST_EMPTY = "game_list_empty"
    LIST_GAMES = "list_games"
    CREATE_GAME = "create_game"
    OPEN_GAME = "open_game"
    GAME_CREATED = "game_created"
    GAME_LIST_CHANGED = "game_list_changed"
    START_GAME = "start_game"
    INVALID_WORDS = "invalid_words"
    VALID_WORDS = "valid_words"
    GAME_STATE = "game_state"
    GET_GAME_STATE = "get_game_state"
    MAKE_MOVE = "make_move"

# bonusu režģis: None = parasts, "DL" = dubults burts, "TL" = trīskārš burts,
# "DW" = dubults vārds, "TW" = trīskārš vārds, "START" = sākuma lauciņš
def make_bonus_grid():
    grid = [[None] * 15 for _ in range(15)]

    for i in [0, 3, 7, 11, 14]:
        for j in [0, 3, 7, 11, 14]:
            grid[i][j] = "DL"
    for i in [2, 6, 8, 12]:
        for j in [2, 6, 8, 12]:
            grid[i][j] = "DL"
    for i in [0, 7, 14]:
        for j in [0, 7, 14]:
            grid[i][j] = "TW"
    for i in [1, 5, 9, 13]:
        for j in [1, 5, 9, 13]:
            grid[i][j] = "TL"
    for i in [1, 2, 3, 4, 10, 11, 12, 13]:
        grid[i][i] = grid[i][14 - i] = "DW"

    grid[7][7] = "START"
    return grid

BONUS_GRID = make_bonus_grid()

def empty_letter_grid():
    return [[None] * 15 for _ in range(15)]

LETTERS = {
    "A": {"count": 8, "points": 1},
    "Ā": {"count": 4, "points": 2},
    "B": {"count": 2, "points": 3},
    "C": {"count": 2, "points": 2},
    "Č": {"count": 2, "points": 4},
    "D": {"count": 2, "points": 2},
    "E": {"count": 7, "points": 1},
    "Ē": {"count": 3, "points": 2},
    "F": {"count": 1, "points": 4},
    "G": {"count": 2, "points": 2},
    "Ģ": {"count": 2, "points": 5},
    "H": {"count": 1, "points": 5},
    "I": {"count": 6, "points": 1},
    "Ī": {"count": 3, "points": 2},
    "J": {"count": 2, "points": 4},
    "K": {"count": 3, "points": 1},
    "Ķ": {"count": 2, "points": 6},
    "L": {"count": 4, "points": 1},
    "Ļ": {"count": 2, "points": 5},
    "M": {"count": 3, "points": 2},
    "N": {"count": 4, "points": 1},
    "Ņ": {"count": 2, "points": 6},
    "O": {"count": 2, "points": 2},
    "P": {"count": 3, "points": 2},
    "R": {"count": 4, "points": 1},
    "S": {"count": 4, "points": 1},
    "Š": {"count": 2, "points": 6},
    "T": {"count": 4, "points": 1},
    "U": {"count": 4, "points": 1},
    "Ū": {"count": 2, "points": 3},
    "V": {"count": 3, "points": 6},
    "Z": {"count": 2, "points": 8},
    "Ž": {"count": 2, "points": 10},
    "?": {"count": 2, "points": 0}
}

def new_bag():
    return [letter for letter, info in LETTERS.items() for _ in range(info["count"])]