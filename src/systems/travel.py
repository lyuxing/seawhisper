"""Travel system with sea events."""
from typing import List, Tuple, Optional, Callable
import random
from dataclasses import dataclass
try:
    from ..models.player import Player
    from ..models.city import City
    from ..models.ship import Ship
except ImportError:
    from models.player import Player
    from models.city import City
    from models.ship import Ship


@dataclass
class SeaEvent:
    """A random event that occurs during sea travel."""
    event_type: str
    description: str
    severity: int  # 1-5
    stat_check: Optional[str] = None  # Which stat to check
    base_difficulty: int = 5


# Event definitions
SEA_EVENTS = [
    SeaEvent("pirate", "Pirates spotted on the horizon!", 3, "combat", 6),
    SeaEvent("pirate", "A pirate ship approaches with hostile intent!", 4, "combat", 8),
    SeaEvent("storm", "Dark clouds gather - a storm approaches!", 3, "navigation", 5),
    SeaEvent("storm", "A fierce tempest batters your ships!", 4, "navigation", 7),
    SeaEvent("calm", "The wind dies completely. Days drift by...", 1, None, 0),
    SeaEvent("fog", "Thick fog engulfs your fleet.", 2, "navigation", 4),
    SeaEvent("cargo", "Floating debris spotted - cargo from a wrecked ship!", 1, None, 0),
    SeaEvent("merchant", "A friendly merchant vessel approaches.", 1, "commerce", 3),
    SeaEvent("whale", "A massive whale surfaces near your ship!", 1, None, 0),
    SeaEvent("dolphin", "A pod of dolphins guides your way.", 1, None, 0),
]


class TravelSystem:
    """Manages sea travel and random events."""

    def __init__(self, seed: Optional[int] = None):
        self.rng = random.Random(seed)
        self.narrative_generator: Optional[Callable] = None

    def set_narrative_generator(self, generator: Callable):
        """Set optional narrative generation function."""
        self.narrative_generator = generator

    def can_travel(self, player: Player, destination: City) -> Tuple[bool, str]:
        """Check if player can travel to destination."""
        if player.current_city == destination.name:
            return False, "You're already there."

        # Check ship durability
        for ship in player.ships:
            if ship.durability <= 0:
                return False, f"{ship.name} is too damaged to sail."

        return True, "Ready to sail."

    def calculate_travel_days(self, player: Player, destination: City,
                               current_city: City) -> int:
        """Calculate travel duration."""
        distance = current_city.distance_to(destination)
        # Base travel speed (distance per day)
        best_speed = max(s.speed for s in player.ships)
        navigation_bonus = player.navigation * 0.1
        effective_speed = best_speed + navigation_bonus
        return max(1, int(distance / effective_speed))

    def resolve_event(self, event: SeaEvent, player: Player) -> dict:
        """Resolve a sea event based on player stats."""
        result = {
            "event": event.event_type,
            "description": event.description,
            "success": True,
            "effects": {"gold": 0, "durability": 0, "reputation": 0, "cargo": {}}
        }

        # Events without checks are always successful
        if event.stat_check is None:
            self._apply_passive_event(event, result, player)
            return result

        # Get player's relevant stat
        player_stat = getattr(player, event.stat_check, 1)
        # Add ship bonuses for combat
        if event.stat_check == "combat":
            player_stat += sum(s.combat_bonus for s in player.ships)

        # Roll for success
        roll = self.rng.randint(1, 10) + player_stat
        difficulty = event.base_difficulty + event.severity

        result["roll"] = roll
        result["difficulty"] = difficulty
        result["success"] = roll >= difficulty

        if result["success"]:
            self._apply_success(event, result, player)
        else:
            self._apply_failure(event, result, player)

        # Apply effects to player
        if result["effects"]["gold"] != 0:
            if result["effects"]["gold"] > 0:
                player.earn_gold(result["effects"]["gold"])
            else:
                player.spend_gold(-result["effects"]["gold"])

        if result["effects"]["durability"] != 0:
            damage = -result["effects"]["durability"]
            for ship in player.ships:
                if damage > 0:
                    ship.take_damage(damage)
                    break

        if result["effects"]["reputation"] != 0:
            player.reputation += result["effects"]["reputation"]

        return result

    def _apply_passive_event(self, event: SeaEvent, result: dict,
                             player: Player):
        """Apply effects for events without stat checks."""
        if event.event_type == "cargo":
            loot = self.rng.randint(10, 50)
            result["effects"]["gold"] = loot
            result["narrative"] = f"You salvage {loot} gold worth of goods."

        elif event.event_type == "calm":
            result["narrative"] = "You drift for an extra day."

        elif event.event_type in ["whale", "dolphin"]:
            result["narrative"] = "A beautiful sight lifts your spirits."
            result["effects"]["reputation"] = 1

        elif event.event_type == "merchant":
            trade_gold = self.rng.randint(5, 20) * player.commerce
            result["effects"]["gold"] = trade_gold
            result["narrative"] = f"You trade some supplies for {trade_gold} gold."

    def _apply_success(self, event: SeaEvent, result: dict, player: Player):
        """Apply success effects."""
        if event.event_type == "pirate":
            plunder = self.rng.randint(20, 100)
            result["effects"]["gold"] = plunder
            result["effects"]["reputation"] = 3
            result["narrative"] = f"Victory! You capture {plunder} gold from the pirates."

        elif event.event_type == "storm":
            result["narrative"] = "Your skillful navigation guides you safely through."

        elif event.event_type == "fog":
            result["narrative"] = "You navigate by the stars and find your way."

        elif event.event_type == "merchant":
            trade_gold = self.rng.randint(10, 40) * player.commerce
            result["effects"]["gold"] = trade_gold
            result["narrative"] = f"Excellent trade! You earn {trade_gold} gold."

    def _apply_failure(self, event: SeaEvent, result: dict, player: Player):
        """Apply failure effects."""
        if event.event_type == "pirate":
            gold_loss = min(player.gold, self.rng.randint(10, 50))
            damage = self.rng.randint(10, 30)
            result["effects"]["gold"] = -gold_loss
            result["effects"]["durability"] = -damage
            result["success"] = False
            result["narrative"] = (f"Defeated! You lose {gold_loss} gold and "
                                   f"take {damage} damage.")

        elif event.event_type == "storm":
            damage = self.rng.randint(5, 25)
            result["effects"]["durability"] = -damage
            result["success"] = False
            result["narrative"] = f"The storm ravages your fleet. {damage} damage taken."

        elif event.event_type == "fog":
            result["narrative"] = "You lose your way. Travel takes longer."
            result["success"] = False

        elif event.event_type == "merchant":
            result["narrative"] = "The deal falls through."

    def travel(self, player: Player, destination: City,
               current_city: City) -> dict:
        """Execute travel with random events."""
        can_go, message = self.can_travel(player, destination)
        if not can_go:
            return {"success": False, "message": message}

        days = self.calculate_travel_days(player, destination, current_city)
        events = self._generate_events(days)

        results = {
            "success": True,
            "destination": destination.name,
            "days": days,
            "events": [],
            "total_effects": {"gold": 0, "durability": 0, "reputation": 0}
        }

        for event in events:
            event_result = self.resolve_event(event, player)
            results["events"].append(event_result)

            for key in results["total_effects"]:
                if key in event_result["effects"]:
                    results["total_effects"][key] += event_result["effects"][key]

            # Generate narrative if generator is set
            if self.narrative_generator:
                event_result["narrative"] = self.narrative_generator(
                    event_result, player
                )

        player.days_elapsed += days
        player.current_city = destination.name

        return results

    def _generate_events(self, days: int) -> List[SeaEvent]:
        """Generate random events for travel duration."""
        # 1-2 events per journey
        num_events = min(2, max(1, days // 3))
        events = self.rng.sample(SEA_EVENTS, num_events)

        # Higher severity events for longer journeys
        if days > 5:
            events = [e for e in events if e.severity >= 2] or events

        return events