import pygame as pg
import pygame_gui as pg_gui
import os
import json
from shared.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from client.screens.login import LoginScreen
from client.screens.lobby import LobbyScreen
from client.screens.game import GameScreen
from client.network import Network

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")
THEME_PATH = os.path.join(os.path.dirname(__file__), "theme.json")

class Switcher:
    def __init__(self, network, manager):
        self.screens = {
            "login": LoginScreen(network, manager, self),
            "lobby": LobbyScreen(network, manager, self),
            "game": GameScreen(network, manager, self)
        }
        self.active = self.screens["login"]
        self.active.show()

    def switch_screen(self, screen, **kwargs):
        self.active.hide()
        self.active = self.screens[screen]
        self.active.show(**kwargs)

def main():
    with open(CONFIG_PATH, encoding="utf-8") as f:
        config = json.load(f)

    SERVER_URL = config["server"]

    pg.init()
    screen = pg.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))
    clock = pg.time.Clock()

    manager = pg_gui.UIManager((SCREEN_WIDTH, SCREEN_HEIGHT), THEME_PATH)
    network = Network(SERVER_URL)
    switcher = Switcher(network, manager)

    alive = True
    while alive:
        # Process player inputs.
        for msg in network.poll():
            switcher.active.handle_message(msg)

        time_delta = clock.tick(60)/1000.0
        for event in pg.event.get():
            if event.type == pg.QUIT:
                alive = False
            manager.process_events(event)
            switcher.active.handle_event(event)

        manager.update(time_delta)
        # all_sprites.update()
        # all_sprites.draw(screen)
        switcher.active.draw(screen)
        manager.draw_ui(screen)
        pg.display.flip()  # Refresh on-screen display

    pg.quit()
    network.ws.close()