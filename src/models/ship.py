"""Ship model - vessel for travel and trade."""
from dataclasses import dataclass, field
from typing import Dict, Any


@dataclass
class Ship:
    """Player ship with stats for travel, combat, and cargo."""
    name: str
    level: int = 1
    durability: int = 100
    max_durability: int = 100

    # Level-based stats lookup
    LEVEL_STATS = {
        1: {"cargo": 50, "speed": 1, "combat_bonus": 0},
        2: {"cargo": 75, "speed": 2, "combat_bonus": 1},
        3: {"cargo": 100, "speed": 3, "combat_bonus": 2},
        4: {"cargo": 150, "speed": 4, "combat_bonus": 3},
        5: {"cargo": 200, "speed": 5, "combat_bonus": 5}
    }

    UPGRADE_COST = {
        1: 300,   # 1 -> 2
        2: 600,   # 2 -> 3
        3: 1200,  # 3 -> 4
        4: 2500   # 4 -> 5
    }

    @property
    def cargo_capacity(self) -> int:
        return self.LEVEL_STATS.get(self.level, self.LEVEL_STATS[1])["cargo"]

    @property
    def speed(self) -> int:
        return self.LEVEL_STATS.get(self.level, self.LEVEL_STATS[1])["speed"]

    @property
    def combat_bonus(self) -> int:
        return self.LEVEL_STATS.get(self.level, self.LEVEL_STATS[1])["combat_bonus"]

    @property
    def upgrade_cost(self) -> int:
        return self.UPGRADE_COST.get(self.level, 0)

    @property
    def can_upgrade(self) -> bool:
        return self.level < 5

    @property
    def health_percentage(self) -> float:
        return self.durability / self.max_durability

    def upgrade(self) -> bool:
        """Upgrade ship level. Returns True if successful."""
        if self.can_upgrade:
            self.level += 1
            self.max_durability = 100 + (self.level * 20)
            self.durability = self.max_durability
            return True
        return False

    def take_damage(self, amount: int) -> int:
        """Apply damage to ship. Returns actual damage taken."""
        actual = min(amount, self.durability)
        self.durability -= actual
        return actual

    def repair(self, amount: int) -> int:
        """Repair ship. Returns amount repaired."""
        repaired = min(amount, self.max_durability - self.durability)
        self.durability += repaired
        return repaired

    def full_repair(self) -> int:
        """Fully repair ship. Returns cost (1 gold per durability point)."""
        cost = self.max_durability - self.durability
        self.durability = self.max_durability
        return cost

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "level": self.level,
            "durability": self.durability,
            "max_durability": self.max_durability
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Ship":
        return cls(
            name=data["name"],
            level=data["level"],
            durability=data["durability"],
            max_durability=data.get("max_durability", 100 + (data["level"] * 20))
        )