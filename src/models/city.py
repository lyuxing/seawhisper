"""City model with investment-based market and distance premiums."""
from dataclasses import dataclass, field
from typing import Dict, List, Any
import random
from .goods import DEFAULT_GOODS


@dataclass
class City:
    """City with market, facilities, and connections."""
    name: str
    region: str
    coordinates: tuple
    connections: List[str]
    specialty_goods: str  # Unique goods for this city
    market_prices: Dict[str, float] = field(default_factory=dict)
    player_investment: int = 0
    guild_investments: Dict[str, int] = field(default_factory=dict)
    discovered: bool = True

    # Region-based price modifiers (base prices)
    REGION_MODIFIERS = {
        "europe": {"Spices": 1.5, "Silk": 1.6, "Porcelain": 1.8, "Tea": 1.5, "Ivory": 1.4},
        "mediterranean": {"Spices": 1.3, "Wine": 0.8, "Textiles": 0.9, "Silk": 1.4},
        "asia": {"Spices": 0.6, "Silk": 0.7, "Porcelain": 0.6, "Tea": 0.5}
    }

    # Goods limits per type
    GOODS_LIMITS = {
        "Grain": 50, "Spices": 20, "Silk": 15, "Wine": 30,
        "Timber": 40, "Iron": 25, "Textiles": 30, "Porcelain": 10,
        "Tea": 20, "Salt": 35, "Gold Ore": 8, "Ivory": 12
    }

    def __post_init__(self):
        if not self.market_prices:
            self._generate_market_prices()

    @property
    def total_investment(self) -> int:
        return self.player_investment + sum(self.guild_investments.values())

    @property
    def investment_level(self) -> int:
        thresholds = [100, 500, 1500, 5000]
        for i, threshold in enumerate(thresholds):
            if self.total_investment < threshold:
                return i
        return 4

    @property
    def unlocked_goods_count(self) -> int:
        return min(4, 1 + self.investment_level)

    def _generate_market_prices(self) -> None:
        """Generate prices based on region."""
        region_mods = self.REGION_MODIFIERS.get(self.region, {})
        for goods_name in DEFAULT_GOODS:
            base_mod = region_mods.get(goods_name, 1.0)
            variance = random.uniform(-0.15, 0.15)
            self.market_prices[goods_name] = max(0.5, base_mod + variance)

    def get_price(self, goods_name: str) -> int:
        """Get current buy price."""
        if goods_name not in DEFAULT_GOODS:
            return 0
        goods = DEFAULT_GOODS[goods_name]
        modifier = self.market_prices.get(goods_name, 1.0)
        return goods.get_price(modifier)

    def get_sell_price(self, goods_name: str, distance_traveled: int = 0) -> int:
        """Get sell price with distance premium.

        Distance premium: +10% per distance unit traveled (capped at +100%).
        Goods from far away are exotic and valuable!
        """
        if goods_name not in DEFAULT_GOODS:
            return 0

        goods = DEFAULT_GOODS[goods_name]
        base_price = goods.base_price

        # Distance premium: exotic goods from far away are valuable
        # Cap at +100% (double price) for very long distances
        distance_bonus = min(2.0, 1.0 + (distance_traveled * 0.10))

        final_price = int(base_price * distance_bonus)
        return max(1, final_price)

    def get_available_goods(self) -> List[str]:
        """Get available goods based on investment level."""
        base_goods = [g for g in DEFAULT_GOODS.keys() if g != self.specialty_goods]
        rng = random.Random(hash(self.name) % 10000)
        rng.shuffle(base_goods)

        available = []
        count = self.unlocked_goods_count

        for i in range(min(count, 3)):
            if i < len(base_goods):
                available.append(base_goods[i])

        if count >= 4:
            available.append(self.specialty_goods)

        return available[:4]

    def get_goods_limit(self, goods_name: str) -> int:
        """Get max purchase limit."""
        base_limit = self.GOODS_LIMITS.get(goods_name, 20)
        multiplier = 1.0 + (self.investment_level * 0.2)
        return int(base_limit * multiplier)

    def update_prices(self) -> None:
        """Update market prices."""
        region_mods = self.REGION_MODIFIERS.get(self.region, {})
        for goods_name in DEFAULT_GOODS:
            current = self.market_prices.get(goods_name, 1.0)
            drift = random.uniform(-0.1, 0.1)
            base_mod = region_mods.get(goods_name, 1.0)
            regression = (base_mod - current) * 0.1
            new_price = current + drift + regression
            self.market_prices[goods_name] = max(0.5, min(2.5, new_price))

    def player_invest(self, amount: int) -> tuple:
        self.player_investment += amount
        return True, f"Invested {amount}g. Level: {self.investment_level}"

    def guild_invest(self, guild_name: str, amount: int) -> None:
        self.guild_investments[guild_name] = self.guild_investments.get(guild_name, 0) + amount

    def distance_to(self, other: "City") -> int:
        """Calculate travel distance."""
        dx = abs(self.coordinates[0] - other.coordinates[0])
        dy = abs(self.coordinates[1] - other.coordinates[1])
        return int((dx + dy) * 0.5 + max(dx, dy) * 0.5)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name, "region": self.region,
            "coordinates": self.coordinates, "connections": self.connections.copy(),
            "specialty_goods": self.specialty_goods,
            "market_prices": self.market_prices.copy(),
            "player_investment": self.player_investment,
            "guild_investments": self.guild_investments.copy(),
            "discovered": self.discovered
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "City":
        city = cls(
            name=data["name"], region=data["region"],
            coordinates=tuple(data["coordinates"]),
            connections=data["connections"].copy(),
            specialty_goods=data.get("specialty_goods", "Grain")
        )
        city.market_prices = data.get("market_prices", {})
        city.player_investment = data.get("player_investment", 0)
        city.guild_investments = data.get("guild_investments", {})
        city.discovered = data.get("discovered", True)
        return city
