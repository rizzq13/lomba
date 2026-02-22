"""
entities/customer.py — Customer sprite with order bubble and patience bar
"""
import random
import arcade
from constants import (
    CUSTOMER_MAX_PATIENCE,
    COLOR_BAR_BG, COLOR_BAR_GREEN, COLOR_BAR_YELLOW, COLOR_BAR_RED,
    COLOR_WHITE, COLOR_BLACK, COLOR_GOLD,
    FOOD_GORENGAN, FOOD_KOLAK, FOOD_ESBUAH,
    CUSTOMER_SCALE, ORDER_ICON_SIZE,
    asset
)

CUSTOMER_TEXTURES = [
    asset("customer_1.png"),
    asset("customer_2.png"),
    asset("customer_3.png"),
]

ALL_POSSIBLE_ORDERS = [
    [FOOD_GORENGAN],
    [FOOD_KOLAK],
    [FOOD_ESBUAH],
    [FOOD_GORENGAN, FOOD_ESBUAH],
    [FOOD_KOLAK, FOOD_ESBUAH],
    [FOOD_GORENGAN, FOOD_KOLAK],
]


class Customer(arcade.Sprite):
    """A customer waiting for their order."""

    def __init__(self, x: float, y: float, scale: float = CUSTOMER_SCALE):
        texture_path = random.choice(CUSTOMER_TEXTURES)
        super().__init__(texture_path, scale=scale)
        self.center_x = x
        self.center_y = y

        self.order: list = random.choice(ALL_POSSIBLE_ORDERS)[:]
        self.patience: float = CUSTOMER_MAX_PATIENCE
        self.max_patience: float = CUSTOMER_MAX_PATIENCE
        self.served: bool = False

    # ------------------------------------------------------------------
    @property
    def patience_ratio(self) -> float:
        return max(self.patience / self.max_patience, 0.0)

    def update(self, delta_time: float = 1/60):
        if not self.served:
            self.patience -= delta_time

    def is_gone(self) -> bool:
        """True if patience ran out or customer has been served."""
        return self.patience <= 0 or self.served

    # ------------------------------------------------------------------
    def draw_order_bubble(self):
        """Draw speech bubble above customer showing desired items."""
        bx = self.center_x
        by = self.center_y + self.height / 2 + 10

        bubble_w = max(60, len(self.order) * 48 + 16)
        bubble_h = 52

        # Bubble background
        arcade.draw_rect_filled(
            arcade.XYWH(bx, by + bubble_h / 2, bubble_w, bubble_h),
            (255, 255, 240, 230)
        )
        arcade.draw_rect_outline(
            arcade.XYWH(bx, by + bubble_h / 2, bubble_w, bubble_h),
            (180, 140, 80),
            border_width=2
        )

        # Food icons inside bubble
        icon_size = ORDER_ICON_SIZE
        start_x = bx - (len(self.order) - 1) * (icon_size + 4) / 2
        for i, food_name in enumerate(self.order):
            from entities.food_item import FOOD_MAP
            food = FOOD_MAP.get(food_name)
            if food:
                tex = arcade.load_texture(food.texture_cooked)
                arcade.draw_texture_rect(
                    tex,
                    arcade.XYWH(start_x + i * (icon_size + 4), by + bubble_h / 2, icon_size, icon_size)
                )

    def draw_patience_bar(self):
        """Draw patience bar below the customer sprite."""
        bar_w = self.width * 0.85
        bar_h = 8
        bx = self.center_x
        by = self.center_y - self.height / 2 - 14

        arcade.draw_rect_filled(
            arcade.XYWH(bx, by, bar_w, bar_h),
            COLOR_BAR_BG
        )

        ratio = self.patience_ratio
        if ratio > 0.5:
            color = COLOR_BAR_GREEN
        elif ratio > 0.25:
            color = COLOR_BAR_YELLOW
        else:
            color = COLOR_BAR_RED

        filled_w = bar_w * ratio
        arcade.draw_rect_filled(
            arcade.XYWH(bx - (bar_w - filled_w) / 2, by, filled_w, bar_h),
            color
        )
