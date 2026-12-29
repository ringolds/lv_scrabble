import pygame as pg
import pygame_gui as pg_gui
from shared.constants import (COLORS, LETTERS, BOARD_TILE_WIDTH, BOARD_WIDTH,
                              SCREEN_WIDTH, SCREEN_HEIGHT, MESSAGE_TYPE, empty_letter_grid)
from client.sprites.board import Board

RACK_GAP = BOARD_TILE_WIDTH // 5
RACK_W = 7 * BOARD_TILE_WIDTH + 8 * RACK_GAP
RACK_H = BOARD_TILE_WIDTH + 2 * RACK_GAP

GAP = (SCREEN_HEIGHT - BOARD_WIDTH - RACK_H) // 4

BOARD_X = (SCREEN_WIDTH - BOARD_WIDTH) // 2
BOARD_Y = GAP

RACK_X = BOARD_X + (BOARD_WIDTH - RACK_W) // 2
RACK_Y = BOARD_Y + BOARD_WIDTH + 2 * GAP

PANEL_X = BOARD_X + BOARD_WIDTH + GAP

BACK_W = 200
BACK_H = 40
BACK_X = GAP
BACK_Y = GAP


def tile_points(letter):
    if letter == "?" or letter.islower():
        return 0
    return LETTERS[letter]["points"]


class GameScreen:
    def __init__(self, network, manager, switcher):
        self.network = network
        self.manager = manager
        self.switcher = switcher
        self.background = COLORS["light green"]

        self.game_id = None
        self.state = None
        self.error_text = ""
        self.widgets = []
        self.back_button = None

        self.board = Board(empty_letter_grid(), BOARD_X, BOARD_Y)

        self.font_letter = pg.font.SysFont(None, 40)
        self.font_points = pg.font.SysFont(None, 20)
        self.font_info = pg.font.SysFont(None, 32)

    def show(self, game_id):
        self.game_id = game_id
        self.back_button = pg_gui.elements.UIButton(
            relative_rect=pg.Rect(BACK_X, BACK_Y, BACK_W, BACK_H),
            text="Atpakaļ", manager=self.manager)
        self.widgets.append(self.back_button)

        self.state = None
        self.error_text = ""
        self.network.send(MESSAGE_TYPE.GET_GAME_STATE, game_id=game_id)

    def hide(self):
        for w in self.widgets:
            w.kill()
        self.widgets.clear()
        self.back_button = None
        self.state = None
        self.error_text = ""

    def handle_event(self, event):
        if event.type == pg_gui.UI_BUTTON_PRESSED and event.ui_element == self.back_button:
            self.switcher.switch_screen("lobby")

    def handle_message(self, msg):
        if msg["type"] == MESSAGE_TYPE.GAME_STATE and msg["game_id"] == self.game_id:
            self.state = msg
            self.board.set_letters(msg["board"])
            self.error_text = ""
        elif msg["type"] == MESSAGE_TYPE.ERROR:
            self.error_text = msg["message"]

    def draw(self, surface):
        surface.fill(self.background)
        if self.state is None:
            img = self.font_info.render("Ielādē...", True, COLORS["black"])
            surface.blit(img, (PANEL_X, BOARD_Y))
            return
        self.board.draw(surface)
        self.draw_rack(surface)
        self.draw_info(surface)

    def _square(self, surface, x, y, color):
        rect = pg.Rect(x, y, BOARD_TILE_WIDTH, BOARD_TILE_WIDTH)
        pg.draw.rect(surface, COLORS["black"], rect)
        inner = rect.inflate(-BOARD_TILE_WIDTH // 10, -BOARD_TILE_WIDTH // 10)
        pg.draw.rect(surface, color, inner)
        return inner

    def draw_tile(self, surface, letter, x, y):
        inner = self._square(surface, x, y, COLORS["white"])

        shown = letter if letter == "?" or letter.islower() else letter.upper()
        letter_img = self.font_letter.render(shown, True, COLORS["black"])
        surface.blit(letter_img, letter_img.get_rect(center=inner.center))

        points_img = self.font_points.render(str(tile_points(letter)), True, COLORS["red"])
        surface.blit(points_img, points_img.get_rect(bottomright=(inner.right - 3, inner.bottom - 2)))

    def draw_rack(self, surface):
        pg.draw.rect(surface, COLORS["black"], pg.Rect(RACK_X, RACK_Y, RACK_W, RACK_H))
        pg.draw.rect(surface, COLORS["light yellow"],
                     pg.Rect(RACK_X, RACK_Y, RACK_W, RACK_H).inflate(-RACK_GAP, -RACK_GAP))
        for i, letter in enumerate(self.state["rack"]):
            x = RACK_X + RACK_GAP + i * (BOARD_TILE_WIDTH + RACK_GAP)
            y = RACK_Y + RACK_GAP
            self.draw_tile(surface, letter, x, y)

    def draw_info(self, surface):
        s = self.state
        if s["status"] == "finished":
            turn_text = "Spēle beigusies"
        else:
            turn_text = "Gājiens: " + ("tavs" if s["my_turn"] else "pretinieka")

        lines = [
            f"{s['my_name']}: {s['my_score']}",
            f"{s['opp_name']}: {s['opp_score']}",
            f"Kauliņi maisā: {s['bag_count']}",
            turn_text,
        ]
        if self.error_text:
            lines.append(self.error_text)

        for i, text in enumerate(lines):
            img = self.font_info.render(text, True, COLORS["black"])
            surface.blit(img, (PANEL_X, BOARD_Y + i * 40))