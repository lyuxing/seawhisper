"""Player model - core character stats and progression."""
from dataclasses import dataclass, field
from typing import List, Dict, Any
from .ship import Ship


@dataclass
class Player:
    """Player character with stats, ships, and cargo."""
    name: str
    combat: int = 1
    commerce: int = 1
    navigation: int = 1
    reputation: int = 0
    gold: int = 500
    current_city: str = "Lisbon"
    ships: List[Ship] = field(default_factory=list)
    cargo: Dict[str, int] = field(default_factory=dict)
    collected_clues: List[str] = field(default_factory=list)
    treasure_unlocked: bool = False
    days_elapsed: int = 0

    def __post_init__(self):
        if not self.ships:
            self.ships = [Ship(name="The Seeker", level=1)]

    @property
    def total_cargo_capacity(self) -> int:
        return sum(ship.cargo_capacity for ship in self.ships)

    @property
    def total_durability(self) -> int:
        return sum(ship.durability for ship in self.ships)

    @property
    def used_cargo_space(self) -> int:
        return sum(self.cargo.values())

    @property
    def available_cargo_space(self) -> int:
        return self.total_cargo_capacity - self.used_cargo_space

    @property
    def max_navigation_range(self) -> int:
        """Maximum distance player can travel based on navigation and best ship."""
        best_ship_level = max(s.level for s in self.ships) if self.ships else 1
        return self.navigation + best_ship_level

    @property
    def max_rumor_level(self) -> int:
        """Maximum rumor level player can access based on reputation."""
        if self.reputation >= 100:
            return 4
        elif self.reputation >= 50:
            return 3
        elif self.reputation >= 25:
            return 2
        elif self.reputation >= 10:
            return 1
        return 0

    def can_afford(self, amount: int) -> bool:
        return self.gold >= amount

    def spend_gold(self, amount: int) -> bool:
        if self.can_afford(amount):
            self.gold -= amount
            return True
        return False

    def earn_gold(self, amount: int, commerce_bonus: bool = True) -> int:
        """Earn gold with optional commerce multiplier."""
        multiplier = 1.0 + (self.commerce * 0.1) if commerce_bonus else 1.0
        earned = int(amount * multiplier)
        self.gold += earned
        return earned

    def add_cargo(self, goods_name: str, quantity: int) -> bool:
        """Add cargo if space available."""
        if quantity <= self.available_cargo_space:
            self.cargo[goods_name] = self.cargo.get(goods_name, 0) + quantity
            return True
        return False

    def remove_cargo(self, goods_name: str, quantity: int) -> bool:
        """Remove cargo if available."""
        if self.cargo.get(goods_name, 0) >= quantity:
            self.cargo[goods_name] -= quantity
            if self.cargo[goods_name] == 0:
                del self.cargo[goods_name]
            return True
        return False

    def add_clue(self, clue_id: str) -> bool:
        """Add a treasure clue if not already collected."""
        if clue_id not in self.collected_clues:
            self.collected_clues.append(clue_id)
            return True
        return False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "combat": self.combat,
            "commerce": self.commerce,
            "navigation": self.navigation,
            "reputation": self.reputation,
            "gold": self.gold,
            "current_city": self.current_city,
            "ships": [s.to_dict() for s in self.ships],
            "cargo": self.cargo,
            "collected_clues": self.collected_clues,
            "treasure_unlocked": self.treasure_unlocked,
            "days_elapsed": self.days_elapsed
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Player":
        player = cls(
            name=data["name"],
            combat=data["combat"],
            commerce=data["commerce"],
            navigation=data["navigation"],
            reputation=data["reputation"],
            gold=data["gold"],
            current_city=data["current_city"],
            cargo=data["cargo"].copy(),
            collected_clues=data.get("collected_clues", []).copy(),
            treasure_unlocked=data.get("treasure_unlocked", False),
            days_elapsed=data.get("days_elapsed", 0)
        )
        player.ships = [Ship.from_dict(s) for s in data["ships"]]
        return player