import pygame as pg
from shared.constants import SCREEN_WIDTH, SCREEN_HEIGHT, GAMES_PER_PAGE

#ieviesti izmēri vizuālajiem elementiem, tā, lai tie būtu atkarīgi tikai no izmēra un savstarpējā attiecība paliktu tāda pati

#Game.py mainīgie
BOARD_SIZE = int(SCREEN_HEIGHT * 0.72) // 16 * 16
U = BOARD_SIZE // 16
BOARD_MARGIN = (BOARD_SIZE - 15 * U) // 2      

BOARD_X = (SCREEN_WIDTH - BOARD_SIZE) // 2   
GRID_X = BOARD_X + BOARD_MARGIN

# Rack: 7 gabaliņi
RACK_GAP = U // 5
RACK_W = 7 * U + 8 * RACK_GAP
RACK_H = U + 2 * RACK_GAP
RACK_X = BOARD_X + (BOARD_SIZE - RACK_W) // 2 

#vertikālā šķirba starp spēles elementiem
GAP = (SCREEN_HEIGHT - BOARD_SIZE - RACK_H) // 4
BOARD_Y = GAP
GRID_Y = BOARD_Y + BOARD_MARGIN
RACK_Y = BOARD_Y + BOARD_SIZE + 2 * GAP

# info paneļa lokācija
PANEL_X = BOARD_X + BOARD_SIZE + GAP
PANEL_Y = BOARD_Y

# Pogu izmēri/elementi
BUTTON_W = int(SCREEN_WIDTH * 0.1)
BUTTON_H = int(SCREEN_HEIGHT * 0.045)
BACK_RECT = pg.Rect(GAP, GAP, BUTTON_W, BUTTON_H)
SUBMIT_RECT = pg.Rect(PANEL_X, BOARD_Y + BOARD_SIZE // 2, BUTTON_W, BUTTON_H)
RECALL_RECT = pg.Rect(PANEL_X, BOARD_Y + BOARD_SIZE // 2 + BUTTON_H + RACK_GAP,
                      BUTTON_W, BUTTON_H)

# Fontu izmēri arī atkarīgi no ekrāna izmēra
FONT_LETTER = U * 4 // 5
FONT_POINTS = U * 2 // 5
FONT_BONUS = U * 7 // 25
FONT_INFO = U * 16 // 25
POINTS_MARGIN = U // 16

# login.py mainīgie
FORM_W = int(SCREEN_WIDTH * 0.2)
FORM_H = int(SCREEN_HEIGHT * 0.04)
FORM_X = (SCREEN_WIDTH - FORM_W) // 2
FORM_TOP = int(SCREEN_HEIGHT * 0.25)
FORM_STEP = int(SCREEN_HEIGHT * 0.05) 
ERROR_H = int(SCREEN_HEIGHT * 0.05)

# game_list_ite.pym un lobby.py
ITEM_W = int(SCREEN_WIDTH * 0.5)
ITEM_H = int(SCREEN_HEIGHT * 0.1)
ITEM_BORDER_FRAC = 0.1
ITEM_BUTTON_FRAC = 0.2

LIST_GAP = ITEM_H // 5
NAV_H = ITEM_H // 3
BLOCK_W = ITEM_W
NAV_BTN_W = (BLOCK_W - 2 * LIST_GAP) // 3
BLOCK_H = GAMES_PER_PAGE * (ITEM_H + LIST_GAP) + LIST_GAP + NAV_H + LIST_GAP + NAV_H
LIST_X = (SCREEN_WIDTH - BLOCK_W) // 2
LIST_TOP = (SCREEN_HEIGHT - BLOCK_H) // 2
NAV_Y = LIST_TOP + GAMES_PER_PAGE * (ITEM_H + LIST_GAP) + LIST_GAP
CREATE_Y = NAV_Y + NAV_H + LIST_GAP

# create_game_popup.py
POPUP_RECT = pg.Rect(SCREEN_WIDTH // 3, SCREEN_HEIGHT // 3,
                     SCREEN_WIDTH // 3, SCREEN_HEIGHT // 4)
POPUP_MARGIN_X = 0.05
POPUP_MARGIN_Y = 1 / 12
POPUP_ROW_H = 0.2
POPUP_BUTTON_W = 0.3

# gājienu validācijas teksta panelis
PANEL_W = SCREEN_WIDTH - PANEL_X - GAP
MSG_BOX = pg.Rect(PANEL_X, BOARD_Y + BOARD_SIZE // 4, PANEL_W, 2 * U)
POINTS_BOX = pg.Rect(PANEL_X, MSG_BOX.bottom + RACK_GAP, PANEL_W, U)
FONT_MSG = U * 12 // 25
MSG_PAD = U // 4