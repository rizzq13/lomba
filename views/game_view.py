"""
views/game_view.py — The main gameplay loop (Arcade 3.x compatible)
"""
import arcade

from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    LEVEL_DURATION, PLAYER_MAX_LIVES, SCORE_PER_SERVE,
    STATION_FRYER_RECT, STATION_KOLAK_RECT, STATION_DISPENSER_RECT,
    PLATE_SLOTS, asset,
    COLOR_BAR_BG, COLOR_BAR_GREEN, COLOR_BAR_YELLOW, COLOR_BAR_RED,
    COLOR_SELECTED
)
from entities.food_item import GORENGAN, KOLAK, ESBUAH
from entities.station import Station, StationState
from entities.plate import Plate
from managers.customer_manager import CustomerManager
from managers.ui_manager import UIManager


class GameView(arcade.View):
    """Main game view: serving customers with takjil."""

    def __init__(self):
        super().__init__()
        self.background = None

        # Sprite lists (Arcade 3.x requires SpriteList for drawing)
        self.station_list: arcade.SpriteList = None
        self.plate_list:   arcade.SpriteList = None
        self.customer_list: arcade.SpriteList = None

        self.stations: list[Station] = []
        self.plates:   list[Plate] = []

        self.customer_manager: CustomerManager = None
        self.ui_manager: UIManager = None

        self.selected_plate: Plate = None
        self.score:     int   = 0
        self.lives:     int   = PLAYER_MAX_LIVES
        self.time_left: float = LEVEL_DURATION

    # ------------------------------------------------------------------
    def on_show_view(self):
        arcade.set_background_color(arcade.color.BLACK)
        self.background = arcade.load_texture(asset("bg_counter.png"))

        # Sprite lists
        self.station_list  = arcade.SpriteList()
        self.plate_list    = arcade.SpriteList()
        self.customer_list = arcade.SpriteList()

        # --- Stations ---
        fx, fy, fw, fh = STATION_FRYER_RECT
        kx, ky, kw, kh = STATION_KOLAK_RECT
        dx, dy, dw, dh = STATION_DISPENSER_RECT

        fryer     = Station(GORENGAN, asset("station_fryer.png"),    fx, fy, scale=fw / 256)
        kolak     = Station(KOLAK,    asset("station_kolak.png"),    kx, ky, scale=kw / 256)
        dispenser = Station(ESBUAH,   asset("station_dispenser.png"), dx, dy, scale=dw / 256)
        self.stations = [fryer, kolak, dispenser]
        for s in self.stations:
            self.station_list.append(s)

        # --- Plates ---
        self.plates = [Plate(x, y) for x, y in PLATE_SLOTS]
        for p in self.plates:
            self.plate_list.append(p)

        # --- Managers ---
        self.customer_manager = CustomerManager()
        self.ui_manager       = UIManager()

        # Spawn first customer immediately
        self.customer_manager.spawn_customer()
        self._sync_customer_list()

    # ------------------------------------------------------------------
    def on_draw(self):
        self.clear()

        # Background
        arcade.draw_texture_rect(
            self.background,
            arcade.XYWH(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        # Stations (draw via SpriteList, then overlays)
        self.station_list.draw()
        for station in self.stations:
            station.draw_progress_bar()
            station.draw_state_label()

        # Plates
        for plate in self.plates:
            plate.draw_selection_highlight()
        self.plate_list.draw()
        for plate in self.plates:
            plate.draw_food_icons()

        # Customers
        self._sync_customer_list()
        self.customer_list.draw()
        for customer in self.customer_manager.active_customers:
            customer.draw_order_bubble()
            customer.draw_patience_bar()

        # HUD (always on top)
        self.ui_manager.draw(self.score, self.time_left, self.lives)

        # Game-over overlay
        if self.lives <= 0:
            self._draw_overlay("💔 Semua pelanggan kecewa!", (220, 60, 60))

    # ------------------------------------------------------------------
    def on_update(self, delta_time: float):
        if self.lives <= 0:
            return

        # Level timer
        self.time_left -= delta_time
        if self.time_left <= 0:
            self.time_left = 0
            self._end_level(win=True)
            return

        # Update stations
        for station in self.stations:
            station.update(delta_time)

        # Update customers; get departed list
        departed = self.customer_manager.update(delta_time)
        self._sync_customer_list()

        for c in departed:
            if not c.served:
                self.lives -= 1
                if self.lives <= 0:
                    self._end_level(win=False)
                    return

    # ------------------------------------------------------------------
    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int):
        if self.lives <= 0:
            from views.menu_view import MenuView
            self.window.show_view(MenuView())
            return
        if button != arcade.MOUSE_BUTTON_LEFT:
            return

        # 1) Station clicks
        for station in self.stations:
            if self._hit(x, y, station.center_x, station.center_y,
                         station.width, station.height):
                self._handle_station_click(station)
                return

        # 2) Plate clicks
        for plate in self.plates:
            if self._hit(x, y, plate.center_x, plate.center_y,
                         plate.width, plate.height):
                self._handle_plate_click(plate)
                return

        # 3) Customer clicks (only if plate selected)
        if self.selected_plate:
            for customer in self.customer_manager.active_customers:
                if self._hit(x, y, customer.center_x, customer.center_y,
                             customer.width, customer.height):
                    self._handle_serve(customer)
                    return

        # 4) Click elsewhere → deselect
        self._deselect_plate()

    # ------------------------------------------------------------------
    def _handle_station_click(self, station: Station):
        if station.food_type.is_instant:
            # Es Buah → pour directly onto selected plate
            if self.selected_plate and not self.selected_plate.is_full():
                self.selected_plate.add_food(station.food_type)
            return

        if station.state == StationState.IDLE:
            station.start_cooking()

        elif station.state == StationState.DONE:
            target = self.selected_plate or next(
                (p for p in self.plates if not p.is_full()), None
            )
            if target:
                food = station.collect_food()
                target.add_food(food)

        elif station.state == StationState.BURNT:
            station.state   = StationState.IDLE
            station.elapsed = 0.0

    def _handle_plate_click(self, plate: Plate):
        if self.selected_plate == plate:
            self._deselect_plate()
        else:
            self._deselect_plate()
            plate.selected = True
            self.selected_plate = plate

    def _handle_serve(self, customer):
        plate = self.selected_plate
        if plate is None or plate.is_empty():
            return
        if plate.matches_order(customer.order):
            self.score += SCORE_PER_SERVE
            plate.clear()
            self._deselect_plate()
            self.customer_manager.remove_customer(customer)
            self._sync_customer_list()
        else:
            self._deselect_plate()

    def _deselect_plate(self):
        if self.selected_plate:
            self.selected_plate.selected = False
            self.selected_plate = None

    # ------------------------------------------------------------------
    def _sync_customer_list(self):
        """Keep customer_list in sync with customer_manager.active_customers."""
        self.customer_list.clear()
        for c in self.customer_manager.active_customers:
            self.customer_list.append(c)

    @staticmethod
    def _hit(mx, my, cx, cy, w, h) -> bool:
        return abs(mx - cx) <= w / 2 and abs(my - cy) <= h / 2

    def _draw_overlay(self, text: str, color):
        arcade.draw_rect_filled(
            arcade.XYWH(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, SCREEN_WIDTH, SCREEN_HEIGHT),
            (0, 0, 0, 160)
        )
        arcade.draw_text(
            text,
            SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 30,
            color, font_size=40, bold=True,
            anchor_x="center", anchor_y="center"
        )
        arcade.draw_text(
            "Klik di mana saja untuk kembali ke menu",
            SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 30,
            (220, 220, 220), font_size=18,
            anchor_x="center", anchor_y="center"
        )

    def _end_level(self, win: bool):
        from views.game_over_view import GameOverView
        self.window.show_view(GameOverView(self.score, win=win))
