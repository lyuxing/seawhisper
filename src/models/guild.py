"""Guild system - competing merchants in each region."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import random


@dataclass
class Guild:
    """A trading guild that competes for city investment."""
    name: str
    region: str  # Which region this guild operates in
    wealth: int = 1000  # Guild's available gold for investment
    investment_strategy: str = "balanced"  # balanced, aggressive, passive
    base_investment_rate: int = 50  # Base amount invested per cycle

    # Investment history
    investments: Dict[str, int] = field(default_factory=dict)  # city_name -> total invested

    def decide_investment(self, city_name: str, city_total_investment: int) -> int:
        """Decide how much to invest in a city."""
        if city_name not in self.investments:
            self.investments[city_name] = 0

        # Strategy-based decision
        if self.investment_strategy == "aggressive":
            # Try to dominate markets
            target_ratio = 0.6
            current_ratio = self.investments[city_name] / max(1, city_total_investment)
            if current_ratio < target_ratio:
                amount = min(self.wealth, self.base_investment_rate * 2)
            else:
                amount = self.base_investment_rate // 2
        elif self.investment_strategy == "passive":
            # Minimal investment
            amount = self.base_investment_rate // 3
        else:
            # Balanced - maintain presence
            amount = self.base_investment_rate

        return min(amount, self.wealth)

    def invest(self, city_name: str, amount: int) -> None:
        """Make an investment."""
        actual = min(amount, self.wealth)
        self.wealth -= actual
        self.investments[city_name] = self.investments.get(city_name, 0) + actual

    def earn_profit(self, amount: int) -> None:
        """Earn profits from investments."""
        self.wealth += amount

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "region": self.region,
            "wealth": self.wealth,
            "investment_strategy": self.investment_strategy,
            "base_investment_rate": self.base_investment_rate,
            "investments": self.investments.copy()
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Guild":
        return cls(
            name=data["name"],
            region=data["region"],
            wealth=data["wealth"],
            investment_strategy=data["investment_strategy"],
            base_investment_rate=data["base_investment_rate"],
            investments=data["investments"].copy()
        )


# Default guilds for each region
DEFAULT_GUILDS = {
    "europe": [
        Guild("Hanseatic League", "europe", 2000, "aggressive", 80),
        Guild("Merchants Guild", "europe", 1500, "balanced", 60),
    ],
    "mediterranean": [
        Guild("Venetian Traders", "mediterranean", 1800, "aggressive", 70),
        Guild("Genoese Company", "mediterranean", 1200, "balanced", 50),
    ],
    "asia": [
        Guild("Silk Road Guild", "asia", 2500, "balanced", 90),
        Guild(" spice Merchants", "asia", 1600, "aggressive", 75),
    ]
}