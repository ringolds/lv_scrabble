import pygame as pg
import pygame_gui as pg_gui
from shared.constants import COLORS, LETTERS, MESSAGE_TYPE, empty_letter_grid
from shared.game_rules import check_move, score_move
from client.layout import *
from client.sprites.board import Board
from client.sprites.rack import Rack

def wrap_text(text, font, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}" if line else word
        if font.size(trial)[0] <= width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines

class GameScreen:
    def __init__(self, network, manager, switcher):
        self.network = network
        self.manager = manager
        self.switcher = switcher
        self.background = COLORS["light green"]

        self.game_id = None
        self.widgets = []
        self.back_button = None
        self.submit_button = None
        self.recall_button = None

        self.board = Board(empty_letter_grid(), BOARD_X, BOARD_Y)
        self.rack = Rack()

        self.font_letter = pg.font.SysFont(None, FONT_LETTER)
        self.font_points = pg.font.SysFont(None, FONT_POINTS)
        self.font_info = pg.font.SysFont(None, FONT_INFO)
        self.font_msg = pg.font.SysFont(None, FONT_MSG)
        self.info_line_h = self.font_info.get_linesize()

        self._reset()

    def _reset(self):
        self.state = None
        self.error_text = "" #ziņas no servera
        self.check_error = "" #vārdu pārbaude lokāli
        self.valid_words = []
        self.invalid_words = []
        self.move_points = 0
        self.placed = {} #kauliņi novietoti uz laukuma šajā gājienā
        self.dragging = None   
        self.origin = None
        self.rack.clear()

    def show(self, game_id):
        self.game_id = game_id
        self.back_button = pg_gui.elements.UIButton(
            relative_rect=BACK_RECT, text="Atpakaļ", manager=self.manager)
        self.widgets.append(self.back_button)
        self.submit_button = pg_gui.elements.UIButton(
            relative_rect=SUBMIT_RECT, text="Iesniegt gājienu", manager=self.manager)
        self.widgets.append(self.submit_button)
        self.recall_button = pg_gui.elements.UIButton(
            relative_rect=RECALL_RECT, text="Atsaukt", manager=self.manager)
        self.widgets.append(self.recall_button)

        self._reset()
        self.network.send(MESSAGE_TYPE.GET_GAME_STATE, game_id=game_id)

    def hide(self):
        for w in self.widgets:
            w.kill()
        self.widgets.clear()
        self.back_button = self.recall_button = self.submit_button = None
        self._reset()

    def handle_event(self, event):
        if event.type == pg_gui.UI_BUTTON_PRESSED:
            if event.ui_element == self.back_button:
                self.switcher.switch_screen("lobby")
            elif event.ui_element == self.submit_button:
                self._submit()
            elif event.ui_element == self.recall_button:
                self._recall()
        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            self._pick_up(event.pos)
        elif event.type == pg.MOUSEMOTION and self.dragging is not None:
            self.dragging.drag_to(event.pos)
        elif event.type == pg.MOUSEBUTTONUP and event.button == 1 and self.dragging is not None:
            self._drop()

    def handle_message(self, msg):
        if msg["type"] == MESSAGE_TYPE.GAME_STATE and msg["game_id"] == self.game_id:
            self.state = msg
            self.board.set_letters(msg["board"])
            self.rack.set_letters(msg["rack"])
            self.placed.clear()
            self.dragging = None
            self.origin = None
            self.error_text = ""
            self._validate()
        elif msg["type"] == MESSAGE_TYPE.ERROR:
            self.error_text = msg["message"]

    def _validate(self):
        self.error_text = ""
        self.check_error = ""
        self.valid_words = []
        self.invalid_words = []
        self.move_points = 0
        if not self.placed or self.state is None:
            return

        tiles = [{"row": r, "col": c, "letter": t.letter} for (r, c), t in self.placed.items()]
        result = check_move(tiles, self.state["board"])

        if result["type"] == MESSAGE_TYPE.VALID_WORDS:
            self.valid_words = result["words"]
            self.move_points = score_move(self.valid_words, self.state["board"])
        elif result["type"] == MESSAGE_TYPE.INVALID_WORDS:
            self.invalid_words = result["words"]
            self.check_error = "Nav vārdnīcā: " + ", ".join(w.word for w in self.invalid_words)
        else:
            self.check_error = result["message"]

    def _pick_up(self, pos):
        if self.state is None:
            return
        for cell, tile in list(self.placed.items()):
            if tile.rect.collidepoint(pos):
                del self.placed[cell]
                self._start_drag(tile, ("board", cell), pos)
                return
        i = self.rack.slot_at(pos)
        if i is not None and self.rack.slots[i] is not None:
            self._start_drag(self.rack.take(i), ("rack", i), pos)

    def _start_drag(self, tile, origin, pos):
        self.dragging = tile
        self.origin = origin
        tile.start_drag(pos)

    def _drop(self):
        tile, origin = self.dragging, self.origin
        self.dragging = None
        self.origin = None
        pos = tile.rect.center

        #novieto kauliņu uz laukuma
        cell = self.board.cell_at(pos)
        if cell is not None and self._cell_free(cell):
            self._place_on_board(tile, cell)
            self._validate()
            return

        #pārvieto kauliņu secību rindā
        i = self.rack.slot_at(pos)
        if i is not None:
            displaced = self.rack.slots[i]
            if displaced is not None:
                free = origin[1] if origin[0] == "rack" else self.rack.first_empty()
                self.rack.put(free, displaced)
            self.rack.put(i, tile)
            self._validate()
            return

        # invalid drop: back where it came from
        if origin[0] == "rack":
            self.rack.put(origin[1], tile)
        else:
            self._place_on_board(tile, origin[1])

    def _cell_free(self, cell):
        r, c = cell
        return self.state["board"][r][c] is None and cell not in self.placed

    def _place_on_board(self, tile, cell):
        tile.rect = self.board.cell_rect(*cell)
        self.placed[cell] = tile

    def _recall(self):
        for tile in self.placed.values():
            self.rack.return_tile(tile)
        self.placed.clear()

    def _submit(self):
        if not self.placed or self.state is None or not self.state["my_turn"]:
            return
        tiles = [{"row": r, "col": c, "letter": t.letter}
                 for (r, c), t in self.placed.items()]
        self.network.send(MESSAGE_TYPE.MAKE_MOVE, game_id=self.game_id, placed_tiles=tiles)

    def _word_rect(self, word):
        dr, dc = (1, 0) if word.down else (0, 1)
        rects = [self.board.cell_rect(word.row + i * dr, word.col + i * dc)
                 for i in range(len(word.word))]
        return rects[0].unionall(rects[1:])

    def _draw_outline(self, surface, word, color):
        rect = self._word_rect(word).inflate(U // 5, U // 5)
        pg.draw.rect(surface, color, rect, width=U // 10)

    def _draw_message(self, surface):
        pg.draw.rect(surface, COLORS["black"], MSG_BOX)
        inner = MSG_BOX.inflate(-U // 10, -U // 10)
        pg.draw.rect(surface, COLORS["white"], inner)

        text = self.error_text or self.check_error
        if not text:
            return
        y = inner.top + MSG_PAD
        for line in wrap_text(text, self.font_msg, inner.width - 2 * MSG_PAD):
            img = self.font_msg.render(line, True, COLORS["red"])
            surface.blit(img, (inner.left + MSG_PAD, y))
            y += self.font_msg.get_linesize()

    def _draw_points(self, surface):
        if not self.valid_words:
            return
        img = self.font_info.render(f"Punkti: {self.move_points}", True, COLORS["black"])
        surface.blit(img, img.get_rect(midleft=(POINTS_BOX.left, POINTS_BOX.centery)))

    def draw(self, surface):
        surface.fill(self.background)
        if self.state is None:
            img = self.font_info.render("Ielādē...", True, COLORS["black"])
            surface.blit(img, (PANEL_X, PANEL_Y))
            return
        self.board.draw(surface)
        for tile in self.placed.values():
            tile.draw(surface, self.font_letter, self.font_points)
        for word in self.valid_words:
            self._draw_outline(surface, word, COLORS["green"])
        for word in self.invalid_words:
            self._draw_outline(surface, word, COLORS["red"])
        self.rack.draw(surface, self.font_letter, self.font_points)
        if self.dragging is not None:
            self.dragging.draw(surface, self.font_letter, self.font_points)

        self._draw_message(surface)
        self._draw_points(surface)
        self.draw_info(surface)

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
            surface.blit(img, (PANEL_X, PANEL_Y + i * self.info_line_h))