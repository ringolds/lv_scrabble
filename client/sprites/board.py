import pygame as pg
from shared.constants import COLORS, BOARD_TILE_WIDTH, BOARD_WIDTH, SCREEN_HEIGHT, SCREEN_WIDTH, BONUS_GRID
class BoardTile(pg.sprite.Sprite):
    def __init__(self, type, value=None, *groups):
        pg.sprite.Sprite.__init__(self, *groups)
        self.type = type
        self.value = value
        #letter x2
        if self.type == "DL":
            self.color = COLORS["light blue"]
            self.text = "burts 2x"
        #letter x3
        elif self.type == "TL":
            self.color = COLORS["light green"] 
            self.text = "burts 3x"
        #word x2
        elif self.type == "DW":
            self.color = COLORS["light yellow"]
            self.text = "vārds 2x"
        #word x3
        elif self.type == "TW": 
            self.color = COLORS["light red"]
            self.text = "vārds 3x"
        elif self.type == "START":
            self.color = COLORS["red"]
            self.text ="starts"
        else:
            self.color = COLORS["white"]
            self.text = ""

        if self.value is not None:
            self.color = COLORS["white"]
            self.text = self.value

        self.image = pg.Surface((BOARD_TILE_WIDTH,BOARD_TILE_WIDTH))
        self.rect = self.image.get_rect()
        self.image.fill(COLORS["black"])
        inner = self.image.get_rect().inflate(-BOARD_TILE_WIDTH//10, -BOARD_TILE_WIDTH//10)
        pg.draw.rect(self.image, self.color, inner)

        font = pg.font.SysFont(None, 14)
        text = font.render(self.text, True, COLORS["black"])
        self.image.blit(text, text.get_rect(center = inner.center))

    def update(self, *args, **kwargs):
        return super().update(*args, **kwargs)
        pass

    def draw(self, surface):
        surface.blit(self.image, self.rect)


class Board(pg.sprite.Sprite):
    def __init__(self, letters, x, y):
        pg.sprite.Sprite.__init__(self)
        self.image = pg.Surface((BOARD_WIDTH, BOARD_WIDTH))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.set_letters(letters)

    def set_letters(self, letters):
        self.image.fill(COLORS["black"])
        pg.draw.rect(self.image, COLORS["white"],
                     self.image.get_rect().inflate(-BOARD_TILE_WIDTH // 5, -BOARD_TILE_WIDTH // 5))
        offset = BOARD_TILE_WIDTH // 10
        for r in range(15):
            for c in range(15):
                tile = BoardTile(BONUS_GRID[r][c], letters[r][c])
                tile.rect.topleft = (c * BOARD_TILE_WIDTH + offset,
                                     r * BOARD_TILE_WIDTH + offset)
                tile.draw(self.image)

    def draw(self, surface):
        surface.blit(self.image, self.rect)