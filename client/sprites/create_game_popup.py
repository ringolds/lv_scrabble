import pygame as pg
import pygame_gui as pg_gui
from client.layout import *

class CreateGamePopup:
    def __init__(self, manager, on_submit, on_close):
        self.manager = manager
        self.on_submit = on_submit
        self.on_close = on_close

        self.window = pg_gui.elements.UIWindow(
            rect=POPUP_RECT, manager=manager, window_display_title="Izveidot spēli")

        container = self.window.get_container()
        width, height = container.rect.width, container.rect.height

        margin_x = int(width * POPUP_MARGIN_X)
        margin_y = int(height * POPUP_MARGIN_Y)
        row_h = int(height * POPUP_ROW_H)
        gap = margin_y

        self.opponent_entry = pg_gui.elements.UITextEntryLine(
            relative_rect=pg.Rect(margin_x, margin_y, width - 2 * margin_x, row_h),
            manager=manager, container=self.window)

        self.submit_button = pg_gui.elements.UIButton(
            relative_rect=pg.Rect(margin_x, margin_y + row_h + gap, int(width * POPUP_BUTTON_W), row_h),
            text="Izveidot", manager=manager, container=self.window)

        self.error_label = pg_gui.elements.UILabel(
            relative_rect=pg.Rect(margin_x, margin_y + 2 * (row_h + gap), width - 2 * margin_x, row_h),
            text="", manager=manager, container=self.window)

    def handle_event(self, event):
        if event.type == pg_gui.UI_BUTTON_PRESSED and event.ui_element == self.submit_button:
            self.on_submit(self.opponent_entry.get_text())
        elif event.type == pg_gui.UI_WINDOW_CLOSE and event.ui_element == self.window:
            self.on_close()

    def show_error(self, message):
        self.error_label.set_text(message)

    def close(self):
        self.window.kill()