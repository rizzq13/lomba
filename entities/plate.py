"""
entities/plate.py — Plate sprite that holds prepared food items
"""
import arcade
from constants import asset, COLOR_SELECTED, COLOR_WHITE, PLATE_SCALE, FOOD_ICON_SIZE


class Plate(arcade.Sprite):
    """
    A plate that sits on the counter. Can hold up to 3 food items.
    """
    MAX_ITEMS = 3

    def __init__(self, x: float, y: float, scale: float = PLATE_SCALE):
        super().__init__(asset("plate.png"), scale=scale)
        self.center_x = x
        self.center_y = y

        self.items: list = []   # list of FoodItem
        self.selected: bool = False

    # ------------------------------------------------------------------
    def add_food(self, food_item) -> bool:
        """Add a FoodItem to the plate. Returns True on success."""
        if len(self.items) < self.MAX_ITEMS:
            self.items.append(food_item)
            return True
        return False

    def is_full(self) -> bool:
        return len(self.items) >= self.MAX_ITEMS

    def is_empty(self) -> bool:
        return len(self.items) == 0

    def clear(self):
        self.items.clear()

    def matches_order(self, order: list) -> bool:
        """
        Check if the plate satisfies a customer order (list of food names).
        Order is satisfied if every item in order is present on plate.
        """
        plate_names = [f.name for f in self.items]
        for food_name in order:
            if food_name in plate_names:
                plate_names.remove(food_name)
            else:
                return False
        return True

    # ------------------------------------------------------------------
    def draw_food_icons(self):
        """Draw small food icons stacked on top of the plate."""
        icon_size = FOOD_ICON_SIZE
        offsets = [(-icon_size, 0), (0, 0), (icon_size, 0)]

        for i, food in enumerate(self.items):
            if i >= len(offsets):
                break
            ox, oy = offsets[i]
            texture = arcade.load_texture(food.texture_cooked)
            arcade.draw_texture_rect(
                texture,
                arcade.XYWH(self.center_x + ox, self.center_y + 28, icon_size, icon_size)
            )

    def draw_selection_highlight(self):
        if self.selected:
            arcade.draw_rect_outline(
                arcade.XYWH(self.center_x, self.center_y, self.width + 8, self.height + 8),
                COLOR_SELECTED[:3],
                border_width=4
            )
