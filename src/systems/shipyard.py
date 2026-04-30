"""Shipyard system for buying and upgrading ships."""
from typing import List, Tuple
try:
    from ..models.player import Player
    from ..models.ship import Ship
except ImportError:
    from models.player import Player
    from models.ship import Ship


class ShipyardSystem:
    """Handles ship purchases, upgrades, and repairs."""

    # Ships available for purchase
    SHIP_TEMPLATES = {
        "Caravel": {"level": 1, "cost": 500},
        "Carrack": {"level": 2, "cost": 1200},
        "Galleon": {"level": 3, "cost": 2500},
        "East Indiaman": {"level": 4, "cost": 5000},
        "Treasure Ship": {"level": 5, "cost": 10000}
    }

    REPAIR_COST_PER_POINT = 2

    def get_available_ships(self) -> List[Tuple[str, int, int, int]]:
        """Get ships available for purchase: (name, level, cargo, cost)."""
        ships = []
        for name, data in self.SHIP_TEMPLATES.items():
            level = data["level"]
            cost = data["cost"]
            cargo = Ship.LEVEL_STATS[level]["cargo"]
            ships.append((name, level, cargo, cost))
        return ships

    def buy_ship(self, player: Player, ship_name: str) -> Tuple[bool, str]:
        """Buy a new ship."""
        # Check template exists
        if ship_name not in self.SHIP_TEMPLATES:
            return False, f"Unknown ship type: {ship_name}"

        # Check ship count limit
        if len(player.ships) >= 5:
            return False, "You can only command up to 5 ships."

        template = self.SHIP_TEMPLATES[ship_name]
        cost = template["cost"]

        # Check gold
        if not player.can_afford(cost):
            return False, f"Insufficient gold. Need {cost}, have {player.gold}"

        # Create ship
        player.spend_gold(cost)
        ship = Ship(name=ship_name, level=template["level"])
        player.ships.append(ship)

        return True, f"Purchased {ship_name} for {cost} gold"

    def upgrade_ship(self, player: Player, ship_index: int) -> Tuple[bool, str]:
        """Upgrade a ship's level."""
        if ship_index < 0 or ship_index >= len(player.ships):
            return False, "Invalid ship selection."

        ship = player.ships[ship_index]

        if not ship.can_upgrade:
            return False, f"{ship.name} is already at maximum level."

        cost = ship.upgrade_cost

        if not player.can_afford(cost):
            return False, f"Insufficient gold. Need {cost}, have {player.gold}"

        player.spend_gold(cost)
        ship.upgrade()

        return True, f"Upgraded {ship.name} to level {ship.level} for {cost} gold"

    def repair_ship(self, player: Player, ship_index: int,
                    amount: int = None) -> Tuple[bool, str, int]:
        """Repair a ship. Returns success, message, cost."""
        if ship_index < 0 or ship_index >= len(player.ships):
            return False, "Invalid ship selection.", 0

        ship = player.ships[ship_index]

        if ship.durability >= ship.max_durability:
            return False, f"{ship.name} is already at full durability.", 0

        if amount is None:
            # Full repair
            damage = ship.max_durability - ship.durability
            cost = damage * self.REPAIR_COST_PER_POINT
            ship.durability = ship.max_durability
        else:
            repair_amount = min(amount, ship.max_durability - ship.durability)
            cost = repair_amount * self.REPAIR_COST_PER_POINT
            ship.repair(repair_amount)

        if not player.can_afford(cost):
            return False, f"Insufficient gold. Need {cost}, have {player.gold}", 0

        player.spend_gold(cost)
        return True, f"Repaired {ship.name} for {cost} gold", cost

    def repair_all_ships(self, player: Player) -> Tuple[bool, str, int]:
        """Repair all ships. Returns success, message, total cost."""
        total_cost = 0
        repairs_made = []

        for ship in player.ships:
            if ship.durability < ship.max_durability:
                damage = ship.max_durability - ship.durability
                cost = damage * self.REPAIR_COST_PER_POINT
                total_cost += cost
                repairs_made.append(ship.name)

        if total_cost == 0:
            return False, "All ships are already at full durability.", 0

        if not player.can_afford(total_cost):
            return False, f"Insufficient gold. Need {total_cost}, have {player.gold}", 0

        player.spend_gold(total_cost)
        for ship in player.ships:
            ship.durability = ship.max_durability

        return True, f"Repaired {len(repairs_made)} ships for {total_cost} gold", total_cost