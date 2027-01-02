import pygame as pg
from shared.constants import COLORS, BONUS_GRID, LETTERS
from client.layout import *


class BoardTile(pg.sprite.Sprite):
    def __init__(self, type, value=None):
        pg.sprite.Sprite.__init__(self)
        self.type = type
        self.value = value
        self.image = pg.Surface((U, U))
        self.rect = self.image.get_rect()
        self.image.fill(COLORS["black"])
        inner = self.image.get_rect().inflate(-U // 10, -U // 10)

        if self.value is not None:
            pg.draw.rect(self.image, COLORS["grey"], inner)
            shown = self.value if self.value == "?" or self.value.islower() else self.value.upper()
            font_letter = pg.font.SysFont(None, FONT_LETTER)
            img = font_letter.render(shown, True, COLORS["black"])
            self.image.blit(img, img.get_rect(center=inner.center))

            points = 0 if self.value == "?" or self.value.islower() else LETTERS[self.value]["points"]
            font_points = pg.font.SysFont(None, FONT_POINTS)
            pts = font_points.render(str(points), True, COLORS["red"])
            self.image.blit(pts, pts.get_rect(
                bottomright=(inner.right - POINTS_MARGIN, inner.bottom - POINTS_MARGIN)))
        else:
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
        pg.draw.rect(self.image, COLORS["light yellow"],
                     self.image.get_rect().inflate(-U // 5, -U // 5))
        for r in range(15):
            for c in range(15):
                tile = BoardTile(BONUS_GRID[r][c], letters[r][c])
                tile.rect.topleft = (BOARD_MARGIN + c * U, BOARD_MARGIN + r * U)
                tile.draw(self.image)

    def cell_rect(self, r, c):
        return pg.Rect(GRID_X + c * U, GRID_Y + r * U, U, U)

    def cell_at(self, pos):
        if pg.Rect(GRID_X, GRID_Y, 15 * U, 15 * U).collidepoint(pos):
            return (pos[1] - GRID_Y) // U, (pos[0] - GRID_X) // U
        return None

    def draw(self, surface):
        surface.blit(self.image, self.rect)