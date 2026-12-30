import pygame as pg
from shared.constants import COLORS, BONUS_GRID
from client.layout import U, BOARD_SIZE, BOARD_MARGIN, FONT_BONUS


class BoardTile(pg.sprite.Sprite):
    def __init__(self, type, value=None):
        pg.sprite.Sprite.__init__(self)
        self.type = type
        self.value = value
        if self.type == "DL":
            self.color = COLORS["light blue"]
            self.text = "burts 2x"
        elif self.type == "TL":
            self.color = COLORS["light green"]
            self.text = "burts 3x"
        elif self.type == "DW":
            self.color = COLORS["light yellow"]
            self.text = "vārds 2x"
        elif self.type == "TW":
            self.color = COLORS["light red"]
            self.text = "vārds 3x"
        elif self.type == "START":
            self.color = COLORS["red"]
            self.text = "starts"
        else:
            self.color = COLORS["white"]
            self.text = ""

        if self.value is not None:
            self.color = COLORS["white"]
            self.text = self.value

        self.image = pg.Surface((U, U))
        self.rect = self.image.get_rect()
        self.image.fill(COLORS["black"])
        inner = self.image.get_rect().inflate(-U // 10, -U // 10)
        pg.draw.rect(self.image, self.color, inner)

        font = pg.font.SysFont(None, FONT_BONUS)
        text = font.render(self.text, True, COLORS["black"])
        self.image.blit(text, text.get_rect(center=inner.center))

    def draw(self, surface):
        surface.blit(self.image, self.rect)


class Board(pg.sprite.Sprite):
    def __init__(self, letters, x, y):
        pg.sprite.Sprite.__init__(self)
        self.image = pg.Surface((BOARD_SIZE, BOARD_SIZE))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.set_letters(letters)

    def set_letters(self, letters):
        self.image.fill(COLORS["black"])
        pg.draw.rect(self.image, COLORS["white"],
                     self.image.get_rect().inflate(-U // 5, -U // 5))
        for r in range(15):
            for c in range(15):
                tile = BoardTile(BONUS_GRID[r][c], letters[r][c])
                tile.rect.topleft = (BOARD_MARGIN + c * U, BOARD_MARGIN + r * U)
                tile.draw(self.image)

    def draw(self, surface):
        surface.blit(self.image, self.rect)