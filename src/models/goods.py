"""Goods and cargo models for trading system."""
from dataclasses import dataclass, field
from typing import Dict, List, Any
import random


@dataclass
class Goods:
    """Trade goods with base prices and categories."""
    name: str
    base_price: int
    category: str
    volatility: float = 0.3  # Price variance factor

    def get_price(self, city_modifier: float = 1.0, randomness: float = None) -> int:
        """Calculate current price with city modifier and randomness."""
        if randomness is None:
            randomness = random.uniform(-self.volatility, self.volatility)
        modifier = city_modifier + randomness
        return max(1, int(self.base_price * modifier))


# Default goods catalog
DEFAULT_GOODS: Dict[str, Goods] = {
    "Grain": Goods("Grain", 10, "food", 0.2),
    "Spices": Goods("Spices", 50, "luxury", 0.5),
    "Silk": Goods("Silk", 80, "luxury", 0.6),
    "Wine": Goods("Wine", 30, "drink", 0.3),
    "Timber": Goods("Timber", 15, "material", 0.2),
    "Iron": Goods("Iron", 25, "material", 0.25),
    "Textiles": Goods("Textiles", 35, "craft", 0.35),
    "Porcelain": Goods("Porcelain", 100, "luxury", 0.7),
    "Tea": Goods("Tea", 60, "luxury", 0.5),
    "Salt": Goods("Salt", 20, "food", 0.2),
    "Gold Ore": Goods("Gold Ore", 150, "precious", 0.8),
    "Ivory": Goods("Ivory", 120, "luxury", 0.6),
}


@dataclass
class Cargo:
    """Cargo manifest for a ship or player."""
    items: Dict[str, int] = field(default_factory=dict)

    @property
    def total_quantity(self) -> int:
        return sum(self.items.values())

    def add(self, goods_name: str, quantity: int) -> None:
        self.items[goods_name] = self.items.get(goods_name, 0) + quantity

    def remove(self, goods_name: str, quantity: int) -> bool:
        if self.items.get(goods_name, 0) >= quantity:
            self.items[goods_name] -= quantity
            if self.items[goods_name] == 0:
                del self.items[goods_name]
            return True
        return False

    def get_quantity(self, goods_name: str) -> int:
        return self.items.get(goods_name, 0)


@dataclass
class MarketListing:
    """Goods available in a city market."""
    goods_name: str
    quantity: int
    price: int