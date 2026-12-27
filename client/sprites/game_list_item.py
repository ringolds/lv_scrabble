import pygame as pg
import pygame_gui as pg_gui
from shared.constants import COLORS, SCREEN_HEIGHT, SCREEN_WIDTH, BONUS_GRID

class GameListItem(pg.sprite.Sprite):
    def __init__(self, game_id, opponent, my_turn, is_creator, status, x, y, manager, *groups):
        pg.sprite.Sprite.__init__(self, *groups)
        self.game_id = game_id
        self.opponent = opponent
        self.my_turn = my_turn
        self.is_creator = is_creator
        self.status = status
        self.x = x
        self.y = y
        self.manager = manager

        self.image = pg.Surface((SCREEN_WIDTH//2, SCREEN_HEIGHT//10))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))
        self.image.fill(COLORS["black"])
        w, h = self.image.get_size()
        border = h // 10 
        inner = self.image.get_rect().inflate(-2*border, -2*border)
        pg.draw.rect(self.image, COLORS["cyan"], inner)

        button_w = w * 20 // 100
        text_w = inner.width - button_w
        self.text_offset = pg.Rect(inner.left, inner.top, text_w, inner.height)
        self.button_offset = pg.Rect(inner.right - button_w, inner.top, button_w, inner.height)
    
        self.text = f"Pretinieks: {opponent}, gājiens: "
        if self.my_turn:
            self.text = self.text + "tavs"
            button_text = "spēlēt"
        else:
            self.text = self.text + "pretinieka"
            button_text = "skatīties"
        if self.status == "proposed" and not self.is_creator:
            self.text = f"Pretinieks: {opponent} izaicina!"

        self.text_box = pg_gui.elements.UITextBox(
            html_text=self.text, relative_rect=self.text_offset.move(self.x, self.y),
            manager=self.manager, object_id="game_list_text",
        )

        self.button = pg_gui.elements.UIButton(
            relative_rect=self.button_offset.move(self.x, self.y), 
            text=button_text, manager=self.manager, object_id="game_list_button"
        )
