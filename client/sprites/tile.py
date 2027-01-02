import pygame as pg
from shared.constants import COLORS, LETTERS
from client.layout import U, POINTS_MARGIN


def tile_points(letter):
    if letter == "?" or letter.islower():
        return 0
    return LETTERS[letter]["points"]


class Tile(pg.sprite.Sprite):
    def __init__(self, letter, rect):
        pg.sprite.Sprite.__init__(self)
        self.letter = letter
        self.rect = rect.copy()
        self.home = None #Kurš pēc kārtas kauliņu rindā
        self._grab_offset = (0, 0)

    def start_drag(self, pos):
        self._grab_offset = (self.rect.x - pos[0], self.rect.y - pos[1])

    def drag_to(self, pos):
        self.rect.topleft = (pos[0] + self._grab_offset[0], pos[1] + self._grab_offset[1])

    def draw(self, surface, font_letter, font_points):
        pg.draw.rect(surface, COLORS["black"], self.rect)
        inner = self.rect.inflate(-U // 10, -U // 10)
        pg.draw.rect(surface, COLORS["grey"], inner)

        shown = self.letter if self.letter == "?" or self.letter.islower() else self.letter.upper()
        img = font_letter.render(shown, True, COLORS["black"])
        surface.blit(img, img.get_rect(center=inner.center))

        pts = font_points.render(str(tile_points(self.letter)), True, COLORS["red"])
        surface.blit(pts, pts.get_rect(
            bottomright=(inner.right - POINTS_MARGIN, inner.bottom - POINTS_MARGIN)))