import pygame as pg
import pygame_gui as pg_gui
from shared.constants import MESSAGE_TYPE, SCREEN_HEIGHT, SCREEN_WIDTH, COLORS, GAMES_PER_PAGE
from client.sprites.game_list_item import GameListItem
from client.sprites.create_game_popup import CreateGamePopup

class LobbyScreen:
    BLOCK_W = SCREEN_WIDTH // 2
    ITEM_H = SCREEN_HEIGHT // 10
    GAP = ITEM_H // 5
    NAV_BTN_W = (BLOCK_W - 2 * GAP) // 3 
    NAV_H = ITEM_H//3
    BLOCK_H = (GAMES_PER_PAGE * (ITEM_H + GAP)  + 2*GAP + NAV_H + ITEM_H)                    

    LIST_X = (SCREEN_WIDTH - BLOCK_W) // 2
    LIST_TOP = (SCREEN_HEIGHT - BLOCK_H) // 2
    NAV_Y = LIST_TOP + GAMES_PER_PAGE * (ITEM_H + GAP) + GAP
    CREATE_Y = NAV_Y + NAV_H + GAP

    def __init__(self, network, manager, switcher):
        self.network = network
        self.manager = manager
        self.switcher = switcher
        self.games = []
        self.page = 0
        self.background = COLORS["light green"]
        self.game_items = pg.sprite.Group()
        self.items = []
        self.popup = None
        self.widgets = []
        self.prev_button = None
        self.next_button = None
        self.page_label = None
        self.empty_label = None
        self.create_button = None

    def show(self):
        self.hide()
        self.empty_label = pg_gui.elements.UILabel(
            relative_rect=pg.Rect(self.LIST_X, self.LIST_TOP, self.BLOCK_W, self.NAV_H),
            text="Nav nevienas aktīvas spēles šobrīd", manager=self.manager)
        self.widgets.append(self.empty_label)
        self.prev_button = pg_gui.elements.UIButton(
            relative_rect=pg.Rect(self.LIST_X, self.NAV_Y, self.NAV_BTN_W, self.NAV_H),
            text="<", manager=self.manager, object_id="nav_button")
        self.widgets.append(self.prev_button)
        self.page_label = pg_gui.elements.UILabel(
            relative_rect=pg.Rect(self.LIST_X + self.NAV_BTN_W + self.GAP, self.NAV_Y,
                                  self.NAV_BTN_W, self.NAV_H),
            text="", manager=self.manager)
        self.widgets.append(self.page_label)
        self.next_button = pg_gui.elements.UIButton(
            relative_rect=pg.Rect(self.LIST_X + 2 * (self.NAV_BTN_W + self.GAP), self.NAV_Y,
                                  self.NAV_BTN_W, self.NAV_H),
            text=">", manager=self.manager, object_id="nav_button")
        self.widgets.append(self.next_button)
        self.create_button = pg_gui.elements.UIButton(
            relative_rect=pg.Rect(self.LIST_X, self.CREATE_Y, self.BLOCK_W, self.NAV_H),
            text="izveidot spēli", manager=self.manager, object_id="create_button")
        self.widgets.append(self.create_button)
        self._refresh()
        self.close_popup()
        self.network.send(MESSAGE_TYPE.AVAILABLE_GAMES)
            
    def hide(self):
        self._clear_items()
        self.close_popup()
        for w in self.widgets:
            w.kill()
        self.widgets.clear()

    @property
    def page_count(self):
        return max(1, -(-len(self.games) // GAMES_PER_PAGE))

    def set_games(self, games):
        self.games = games
        self.page = min(self.page, self.page_count-1)

        if self.prev_button is not None:  #izsauc, tikai, ja ekrāns ir šobrīd redzams
            self._refresh()

    def _go_to_page(self, page):
        self.page = max(0, min(page, self.page_count))
        self._refresh()

    def _clear_items(self):
        for item in self.items:
            item.button.kill()
            item.text_box.kill()
            item.kill()
        self.items.clear()

    def _refresh(self):
        self._clear_items()

        start = self.page * GAMES_PER_PAGE
        for i, g in enumerate(self.games[start:start + GAMES_PER_PAGE]):
            y = self.LIST_TOP + i * (self.ITEM_H + self.GAP)
            item = GameListItem(
                g["game_id"], g["opponent"], g["your_turn"], g["is_creator"], g["status"], self.LIST_X, y, self.manager, self.game_items,
            )
            self.items.append(item)
        
        has_games = len(self.games) > 0
        self.empty_label.show() if not has_games else self.empty_label.hide()
        for w in (self.prev_button, self.page_label, self.next_button):
            w.show() if has_games else w.hide()

        if has_games:
            self.page_label.set_text(f"{self.page + 1} / {self.page_count}")
            self.prev_button.enable() if self.page > 0 else self.prev_button.disable()
            self.next_button.enable() if self.page < self.page_count - 1 else self.next_button.disable()

    def handle_event(self, event):
        if self.popup is not None:
            self.popup.handle_event(event)
            return
        if event.type != pg_gui.UI_BUTTON_PRESSED:
            return
        if event.ui_element == self.create_button:
            self.popup = CreateGamePopup(self.manager,
                on_submit=self.submit_create_game, on_close=self.close_popup)
        if event.ui_element == self.prev_button:
            self._go_to_page(self.page - 1)
        elif event.ui_element == self.next_button:
            self._go_to_page(self.page + 1)
        else:
            for item in self.items:
                if event.ui_element == item.button:
                    self.switcher.switch_screen("game", game_id=item.game_id)
                    return

    def submit_create_game(self, opponent):
        self.network.send(MESSAGE_TYPE.CREATE_GAME, opponent=opponent)

    def close_popup(self):
        if self.popup is not None:
            self.popup.close()
            self.popup = None

    def handle_message(self, msg):
        if msg["type"] in (MESSAGE_TYPE.GAME_LIST_OK, MESSAGE_TYPE.GAME_LIST_EMPTY):
            self.set_games(msg["games"])
        elif msg["type"] == MESSAGE_TYPE.GAME_CREATED:
            self.close_popup()
            self.network.send(MESSAGE_TYPE.AVAILABLE_GAMES)
        elif msg["type"] == MESSAGE_TYPE.ERROR and self.popup is not None:
            self.popup.show_error(msg["message"])

    def draw(self, surface):
        surface.fill(self.background)