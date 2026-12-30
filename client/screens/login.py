import pygame as pg
import pygame_gui as pg_gui
from shared.constants import MESSAGE_TYPE, SCREEN_HEIGHT, SCREEN_WIDTH, COLORS
from client.layout import *

# form rows, counted from the top
ROW_TITLE, ROW_USERNAME, ROW_PASSWORD, ROW_ACTION, ROW_LINK, ROW_ERROR = range(6)


def row_rect(row, height=FORM_H):
    return pg.Rect(FORM_X, FORM_TOP + row * FORM_STEP, FORM_W, height)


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
            self.title = pg_gui.elements.UILabel(relative_rect=row_rect(ROW_TITLE), text="Pieslēgties", manager=self.manager, object_id="title_label")
            self.login_button = pg_gui.elements.UIButton(
                relative_rect=row_rect(ROW_ACTION), text="Pieslēgties", manager=self.manager)
            self.widgets.append(self.login_button)
            self.signup_link = pg_gui.elements.UIButton(
                relative_rect=row_rect(ROW_LINK), text="Reģistrēties", manager=self.manager, object_id="link_button")
            self.widgets.append(self.signup_link)
        elif state == "signup":
            self.title = pg_gui.elements.UILabel(relative_rect=row_rect(ROW_TITLE), text="Reģistrēties", manager=self.manager, object_id="title_label")
            self.signup_button = pg_gui.elements.UIButton(
                relative_rect=row_rect(ROW_ACTION), text="Reģistrēties", manager=self.manager)
            self.widgets.append(self.signup_button)
            self.login_link = pg_gui.elements.UIButton(
                relative_rect=row_rect(ROW_LINK), text="Pieslēgties", manager=self.manager, object_id="link_button")
            self.widgets.append(self.login_link)           
        self.widgets.append(self.title)
        self.username = pg_gui.elements.UITextEntryLine(
            relative_rect=row_rect(ROW_USERNAME), manager=self.manager)
        self.widgets.append(self.username)
        self.password = pg_gui.elements.UITextEntryLine(
            relative_rect=row_rect(ROW_PASSWORD), manager=self.manager)
        self.password.set_text_hidden(True)
        self.widgets.append(self.password)
        self.error_label = pg_gui.elements.UILabel(
            relative_rect=row_rect(ROW_ERROR, ERROR_H), text="", manager=self.manager)
        self.widgets.append(self.error_label)
            
    def hide(self):
        for w in self.widgets:
            w.kill()
        self.widgets.clear()

    def handle_event(self, event):
        if event.type != pg_gui.UI_BUTTON_PRESSED:
            return
        if event.ui_element == self.login_button:
            self.network.send(MESSAGE_TYPE.LOGIN,
                              username=self.username.get_text(),
                              password=self.password.get_text())
        elif event.ui_element == self.signup_button:
            self.network.send(MESSAGE_TYPE.SIGNUP,
                              username=self.username.get_text(),
                              password=self.password.get_text())
        elif event.ui_element == self.signup_link:
            self.show("signup")
        elif event.ui_element == self.login_link:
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