import pygame as pg
import pygame_gui as pg_gui
from shared.constants import MESSAGE_TYPE, SCREEN_HEIGHT, SCREEN_WIDTH, COLORS

class LoginScreen:
    def __init__(self, network, manager, switcher):
        self.network = network
        self.manager = manager
        self.switcher = switcher
        self.background = COLORS["light green"]
        self.widgets = []

        #lai izvairītos no attribute error
        self.title = None
        self.username = None
        self.password = None
        self.error_label = None
        self.login_button = None
        self.signup_button = None
        self.login_link = None
        self.signup_link = None

    def show(self, state = "login"):
        self.hide()
        if state == "login":
            self.title = pg_gui.elements.UILabel(relative_rect=pg.Rect(SCREEN_WIDTH*0.4, SCREEN_HEIGHT*0.25, SCREEN_WIDTH*0.2, SCREEN_HEIGHT*0.04), text="Pieslēgties", manager=self.manager, object_id="title_label")
            self.login_button = pg_gui.elements.UIButton(
                relative_rect=pg.Rect(SCREEN_WIDTH*0.4, SCREEN_HEIGHT*0.4, SCREEN_WIDTH*0.2, SCREEN_HEIGHT*0.04), text="Pieslēgties", manager=self.manager)
            self.widgets.append(self.login_button)
            self.signup_link = pg_gui.elements.UIButton(
                relative_rect=pg.Rect(SCREEN_WIDTH*0.4, SCREEN_HEIGHT*0.45, SCREEN_WIDTH*0.2, SCREEN_HEIGHT*0.04), text="Reģistrēties", manager=self.manager, object_id="link_button")
            self.widgets.append(self.signup_link)
        elif state == "signup":
            self.title = pg_gui.elements.UILabel(relative_rect=pg.Rect(SCREEN_WIDTH*0.4, SCREEN_HEIGHT*0.25, SCREEN_WIDTH*0.2, SCREEN_HEIGHT*0.04), text="Reģistrēties", manager=self.manager, object_id="title_label")
            self.signup_button = pg_gui.elements.UIButton(
                relative_rect=pg.Rect(SCREEN_WIDTH*0.4, SCREEN_HEIGHT*0.4, SCREEN_WIDTH*0.2, SCREEN_HEIGHT*0.04), text="Reģistrēties", manager=self.manager)
            self.widgets.append(self.signup_button)
            self.login_link = pg_gui.elements.UIButton(
                relative_rect=pg.Rect(SCREEN_WIDTH*0.4, SCREEN_HEIGHT*0.45, SCREEN_WIDTH*0.2, SCREEN_HEIGHT*0.04), text="Pieslēgties", manager=self.manager, object_id="link_button")
            self.widgets.append(self.login_link)           
        self.widgets.append(self.title)
        self.username = pg_gui.elements.UITextEntryLine(
            relative_rect=pg.Rect(SCREEN_WIDTH*0.4, SCREEN_HEIGHT*0.3, SCREEN_WIDTH*0.2, SCREEN_HEIGHT*0.04), manager=self.manager)
        self.widgets.append(self.username)
        self.password = pg_gui.elements.UITextEntryLine(
            relative_rect=pg.Rect(SCREEN_WIDTH*0.4, SCREEN_HEIGHT*0.35, SCREEN_WIDTH*0.2, SCREEN_HEIGHT*0.04), manager=self.manager)
        self.password.set_text_hidden(True)
        self.widgets.append(self.password)
        self.error_label = pg_gui.elements.UILabel(
            relative_rect=pg.Rect(SCREEN_WIDTH*0.4, SCREEN_HEIGHT*0.50, SCREEN_WIDTH*0.2, SCREEN_HEIGHT*0.05), text="", manager=self.manager)
        self.widgets.append(self.error_label)
            
    def hide(self):
        for w in self.widgets:
            w.kill()
        self.widgets.clear()

    def handle_event(self, event):
        if event.type == pg_gui.UI_BUTTON_PRESSED and event.ui_element == self.login_button:
            self.network.send(MESSAGE_TYPE.LOGIN,
                              username=self.username.get_text(),
                              password=self.password.get_text())
        elif event.type == pg_gui.UI_BUTTON_PRESSED and event.ui_element == self.signup_button:
            self.network.send(MESSAGE_TYPE.SIGNUP,
                              username=self.username.get_text(),
                              password=self.password.get_text())
        elif event.type == pg_gui.UI_BUTTON_PRESSED and event.ui_element == self.signup_link:
            self.show("signup")
        elif event.type == pg_gui.UI_BUTTON_PRESSED and event.ui_element == self.login_link:
            self.show("login")

    def handle_message(self, msg):
        self.error_label.set_text("")
        if msg["type"] == MESSAGE_TYPE.SIGNUP_OK: 
            self.switcher.switch_screen("lobby")
        elif msg["type"] == MESSAGE_TYPE.LOGIN_OK:
            self.switcher.switch_screen("lobby")
        elif msg["type"] == MESSAGE_TYPE.ERROR:
            self.error_label.set_text(msg["message"])

    def draw(self, surface):
        surface.fill(self.background)