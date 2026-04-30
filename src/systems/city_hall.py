"""City Hall system for investments and reputation."""
from typing import Tuple
try:
    from ..models.player import Player
    from ..models.city import City
except ImportError:
    from models.player import Player
    from models.city import City


class CityHallSystem:
    """Handles city investments and economic influence."""

    INVESTMENT_COSTS = [200, 400, 800, 1500, 3000]  # Per investment level
    STAT_TRAINING_COST = 100  # Base cost per stat point
    STAT_TRAINING_MULTIPLIER = 1.5  # Cost multiplier per level

    def get_investment_cost(self, city: City) -> int:
        """Get cost for next investment level."""
        level = city.investment_level
        if level >= len(self.INVESTMENT_COSTS):
            return 0
        return self.INVESTMENT_COSTS[level]

    def invest(self, player: Player, city: City) -> Tuple[bool, str]:
        """Invest in city infrastructure."""
        cost = self.get_investment_cost(city)

        if cost == 0:
            return False, f"{city.name} is already at maximum investment."

        if not player.can_afford(cost):
            return False, f"Insufficient gold. Need {cost}, have {player.gold}"

        player.spend_gold(cost)
        city.invest(cost)
        player.reputation += 5

        return True, f"Invested {cost} gold in {city.name}. Reputation +5."

    def get_stat_training_cost(self, current_level: int) -> int:
        """Calculate cost to train a stat from current level."""
        return int(self.STAT_TRAINING_COST *
                   (self.STAT_TRAINING_MULTIPLIER ** (current_level - 1)))

    def train_stat(self, player: Player, stat: str) -> Tuple[bool, str]:
        """Train a player stat at the city hall."""
        current_value = getattr(player, stat, 1)

        if current_value >= 10:
            return False, f"{stat.capitalize()} is already at maximum level."

        cost = self.get_stat_training_cost(current_value)

        if not player.can_afford(cost):
            return False, f"Insufficient gold. Need {cost}, have {player.gold}"

        player.spend_gold(cost)
        setattr(player, stat, current_value + 1)

        return True, (f"Trained {stat.capitalize()} to level {current_value + 1} "
                      f"for {cost} gold.")

    def get_available_training(self, player: Player) -> list:
        """Get list of trainable stats with costs."""
        stats = []
        for stat in ["combat", "commerce", "navigation"]:
            current = getattr(player, stat, 1)
            if current < 10:
                cost = self.get_stat_training_cost(current)
                stats.append((stat, current, cost))
        return stats

    def get_city_status(self, city: City) -> dict:
        """Get detailed city status information."""
        return {
            "name": city.name,
            "region": city.region,
            "investment_level": city.investment_level,
            "investment_benefit": f"+{city.investment_level * 10}% market capacity",
            "connections": city.connections
        }