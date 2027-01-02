import pygame as pg
from shared.constants import COLORS
from client.layout import U, RACK_X, RACK_Y, RACK_W, RACK_H, RACK_GAP
from client.sprites.tile import Tile


class Rack:
    def __init__(self):
        self.slots = [None] * 7

    def clear(self):
        self.slots = [None] * 7

    def set_letters(self, letters):
        self.clear()
        for i, letter in enumerate(letters):
            self.put(i, Tile(letter, self.slot_rect(i)))

    def slot_rect(self, i):
        return pg.Rect(RACK_X + RACK_GAP + i * (U + RACK_GAP), RACK_Y + RACK_GAP, U, U)

    def slot_at(self, pos):
        for i in range(7):
            if self.slot_rect(i).collidepoint(pos):
                return i
        return None

    def first_empty(self):
        for i, tile in enumerate(self.slots):
            if tile is None:
                return i
        return None

    def put(self, i, tile):
        self.slots[i] = tile
        tile.home = i
        tile.rect = self.slot_rect(i)

    def take(self, i):
        tile, self.slots[i] = self.slots[i], None
        return tile

    def return_tile(self, tile):
        # atgriež kauliņu kauliņu rindā
        i = tile.home if self.slots[tile.home] is None else self.first_empty()
        self.put(i, tile)

    def draw(self, surface, font_letter, font_points):
        frame = pg.Rect(RACK_X, RACK_Y, RACK_W, RACK_H)
        pg.draw.rect(surface, COLORS["black"], frame)
        pg.draw.rect(surface, COLORS["white"], frame.inflate(-RACK_GAP, -RACK_GAP))
        for tile in self.slots:
            if tile is not None:
                tile.draw(surface, font_letter, font_points)