import pygame as pg
import pygame_gui as pg_gui
from shared.constants import MESSAGE_TYPE, SCREEN_HEIGHT, SCREEN_WIDTH

class CreateGamePopup:
    def __init__(self, manager, on_submit, on_close):
        self.manager = manager
        self.on_submit = on_submit
        self.on_close = on_close

        self.window = pg_gui.elements.UIWindow(
            rect=pg.Rect(SCREEN_WIDTH // 3, SCREEN_HEIGHT // 3,
                         SCREEN_WIDTH // 3, SCREEN_HEIGHT // 4),
            manager=manager, window_display_title="Izveidot spēli")

        container = self.window.get_container()
        width, height = container.rect.width, container.rect.height

        margin_x = width // 20
        margin_y = height // 12
        row_h = height // 5
        gap = margin_y

        self.opponent_entry = pg_gui.elements.UITextEntryLine(
            relative_rect=pg.Rect(margin_x, margin_y, width - 2 * margin_x, row_h),
            manager=manager, container=self.window)

        self.submit_button = pg_gui.elements.UIButton(
            relative_rect=pg.Rect(margin_x, margin_y + row_h + gap, width * 3 // 10, row_h),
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