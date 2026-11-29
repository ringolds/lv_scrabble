import pygame as pg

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
}

SCREEN_WIDTH = 1980
SCREEN_HEIGHT = 1080
BOARD_WIDTH = 760
BOARD_TILE_WIDTH = 50

class BoardTile(pg.sprite.Sprite):
    def __init__(self, type, *groups):
        pg.sprite.Sprite.__init__(self, *groups)
        self.type = type
        #letter x2
        if self.type == 2:
            self.color = COLORS["light blue"]
            self.text = "burts 2x"
        #letter x3
        elif self.type == 3:
            self.color = COLORS["light green"] 
            self.text = "burts 3x"
        #word x2
        elif self.type == -2:
            self.color = COLORS["light yellow"]
            self.text = "vārds 2x"
        #word x3
        elif self.type == -3: 
            self.color = COLORS["light red"]
            self.text = "vārds 3x"
        elif self.type == 0:
            self.color = COLORS["red"]
            self.text ="starts"
        else:
            self.color = COLORS["white"]
            self.text = ""

        self.image = pg.Surface((BOARD_TILE_WIDTH,BOARD_TILE_WIDTH))
        self.rect = self.image.get_rect()
        self.image.fill(COLORS["black"])
        inner = self.image.get_rect().inflate(-BOARD_TILE_WIDTH/10, -BOARD_TILE_WIDTH/10)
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
    """
    Class for the game board
    """
    def __init__(self, *groups):
        pg.sprite.Sprite.__init__(self, *groups)
        self.grid = [[1 for _ in range(15)] for _ in range(15)]
        self.image = pg.Surface((BOARD_WIDTH, BOARD_WIDTH))
        self.rect = self.image.get_rect()
        self.rect.topleft = ((SCREEN_WIDTH-BOARD_WIDTH)//2, (SCREEN_HEIGHT-BOARD_WIDTH)//2)
        self.image.fill(COLORS["black"])
        pg.draw.rect(self.image, COLORS["white"], self.image.get_rect().inflate(-BOARD_TILE_WIDTH/5, -BOARD_TILE_WIDTH/5))
        self.bonus_tiles()
        for i in range(15):
            for j in range(15):
                tile = BoardTile(self.grid[i][j])
                tile.rect.topleft = (i * BOARD_TILE_WIDTH + BOARD_TILE_WIDTH//10,
                             j * BOARD_TILE_WIDTH + BOARD_TILE_WIDTH//10)
                tile.draw(self.image)
                self.grid[i][j] = tile

        self.update()

    def update(self, *args, **kwargs):
        """We only update the score in update() when it has changed."""
        pass

    def draw(self, surface):
        surface.blit(self.image, self.rect)

    def bonus_tiles(self):
        #double letters
        for i in [0, 3, 7, 11, 14]:
            for j in [0, 3, 7, 11, 14]:
                self.grid[i][j] = 2
        for i in [2, 6, 8, 12]:
            for j in [2, 6, 8, 12]:
                self.grid[i][j] = 2
        #triple words
        for i in [0, 7, 14]:
            for j in [0, 7, 14]:
                self.grid[i][j]=-3
        #triple letters
        for i in [1, 5, 9, 13]:
            for j in [1, 5, 9, 13]:
                self.grid[i][j] = 3
        #double words
        for i in [1, 2, 3, 4, 10, 11, 12, 13]:
            self.grid[i][i] = self.grid[i][14-i] = -2
        
        #start tile
        self.grid[7][7] = 0
        

pg.init()

screen = pg.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))

clock = pg.time.Clock()

board = Board()
all_sprites = pg.sprite.Group(board)
while True:
    # Process player inputs.
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit

    # Do logical updates here.
    # ...

    screen.fill("purple")  # Fill the display with a solid color
    all_sprites.update()
    all_sprites.draw(screen)
    # Render the graphics here.
    # ...

    pg.display.flip()  # Refresh on-screen display
    clock.tick(60)         # wait until next frame (at 60 FPS)

