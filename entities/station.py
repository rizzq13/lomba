"""
entities/station.py — Station sprite with cook/burn state machine
"""
import arcade
from enum import Enum, auto
from constants import COLOR_BAR_BG, COLOR_BAR_GREEN, COLOR_BAR_YELLOW, COLOR_BAR_RED


class StationState(Enum):
    IDLE    = auto()
    COOKING = auto()
    DONE    = auto()
    BURNT   = auto()


class Station(arcade.Sprite):
    """
    A cooking station that can hold one FoodItem at a time.
    States: IDLE → COOKING → DONE → BURNT
    """

    def __init__(self, food_type, texture_path: str, x: float, y: float, scale: float = 1.0):
        super().__init__(texture_path, scale=scale)
        self.center_x = x
        self.center_y = y

        self.food_type  = food_type         # FoodItem instance
        self.state      = StationState.IDLE
        self.elapsed    = 0.0
        self.cook_time  = food_type.cook_time
        self.burn_time  = food_type.burn_time

    # ------------------------------------------------------------------
    def start_cooking(self):
        """Begin cooking. Only works when IDLE."""
        if self.state == StationState.IDLE:
            self.state   = StationState.COOKING
            self.elapsed = 0.0

    def collect_food(self):
        """
        Remove finished food from station → returns the FoodItem.
        Returns None if not DONE.
        """
        if self.state == StationState.DONE:
            self.state   = StationState.IDLE
            self.elapsed = 0.0
            return self.food_type
        return None

    # ------------------------------------------------------------------
    def update(self, delta_time: float = 1/60):
        if self.state == StationState.COOKING:
            self.elapsed += delta_time
            if self.elapsed >= self.cook_time:
                self.state   = StationState.DONE
                self.elapsed = 0.0

        elif self.state == StationState.DONE:
            if self.burn_time > 0:
                self.elapsed += delta_time
                if self.elapsed >= self.burn_time:
                    self.state   = StationState.BURNT
                    self.elapsed = 0.0

    # ------------------------------------------------------------------
    def draw_progress_bar(self):
        """Draw a progress bar above the station showing cook progress."""
        bar_w = self.width * 0.85
        bar_h = 10
        bx = self.center_x - bar_w / 2
        by = self.center_y + self.height / 2 + 8

        # Background
        arcade.draw_rect_filled(
            arcade.XYWH(self.center_x, by + bar_h / 2, bar_w, bar_h),
            COLOR_BAR_BG
        )

        if self.state == StationState.COOKING:
            progress = min(self.elapsed / self.cook_time, 1.0)
            color = COLOR_BAR_GREEN if progress < 0.75 else COLOR_BAR_YELLOW
            arcade.draw_rect_filled(
                arcade.XYWH(bx + (bar_w * progress) / 2, by + bar_h / 2, bar_w * progress, bar_h),
                color
            )
        elif self.state == StationState.DONE and self.burn_time > 0:
            progress = min(self.elapsed / self.burn_time, 1.0)
            arcade.draw_rect_filled(
                arcade.XYWH(bx + (bar_w * progress) / 2, by + bar_h / 2, bar_w * progress, bar_h),
                COLOR_BAR_RED
            )

    # ------------------------------------------------------------------
    def draw_state_label(self):
        """Draw current state text below the station."""
        labels = {
            StationState.IDLE:    ("Klik untuk mulai", (180, 180, 180)),
            StationState.COOKING: ("Memasak...",        (230, 210, 50)),
            StationState.DONE:    ("✓ Siap!",           (80, 220, 100)),
            StationState.BURNT:   ("✗ Gosong!",         (220, 60, 60)),
        }
        text, color = labels[self.state]
        arcade.draw_text(
            text,
            self.center_x,
            self.center_y - self.height / 2 - 18,
            color,
            font_size=11,
            anchor_x="center",
        )
