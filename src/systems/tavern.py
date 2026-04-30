"""Tavern system - the heart of rumor and clue gathering."""
from typing import List, Tuple, Optional
import random
try:
    from ..models.player import Player
    from ..models.city import City
    from ..models.rumor import Rumor, RumorLevel, RUMOR_POOL
    from ..models.treasure import FRAGMENTS
except ImportError:
    from models.player import Player
    from models.city import City
    from models.rumor import Rumor, RumorLevel, RUMOR_POOL
    from models.treasure import FRAGMENTS


class TavernSystem:
    """Manages tavern interactions and rumor distribution."""

    def __init__(self, seed: Optional[int] = None):
        self.rng = random.Random(seed)

    def get_available_npcs(self, city: City, player: Player) -> List[dict]:
        """Get NPCs available to talk to based on city and reputation."""
        npcs = []

        # Always have a bartender
        npcs.append({
            "name": "The Bartender",
            "description": "A weathered old sailor who's seen it all.",
            "max_rumor_level": min(2, player.max_rumor_level)
        })

        # Add travelers based on city
        if city.region == "europe":
            npcs.append({
                "name": "Traveling Merchant",
                "description": "Just arrived from the Mediterranean with stories.",
                "max_rumor_level": min(1, player.max_rumor_level)
            })
        elif city.region == "mediterranean":
            npcs.append({
                "name": "Old Captain",
                "description": "A retired captain with knowledge of the seas.",
                "max_rumor_level": min(3, player.max_rumor_level)
            })
        elif city.region == "asia":
            npcs.append({
                "name": "Mysterious Stranger",
                "description": "Someone who seems to know more than they say.",
                "max_rumor_level": player.max_rumor_level
            })

        # High reputation unlocks special NPCs
        if player.reputation >= 50:
            npcs.append({
                "name": "Treasure Hunter",
                "description": "A fellow seeker of ancient secrets.",
                "max_rumor_level": 4
            })

        return npcs

    def get_rumors_from_npc(self, player: Player, npc: dict,
                            city: City) -> Tuple[bool, str, Optional[Rumor]]:
        """Get a rumor from an NPC."""
        max_level = npc.get("max_rumor_level", 0)
        actual_level = min(max_level, player.max_rumor_level)

        # Filter rumors by level
        available = [r for r in RUMOR_POOL
                     if r["level"] <= actual_level and r["level"] > 0]

        if not available:
            return False, "They have nothing interesting to share right now.", None

        # Weight towards higher level rumors if reputation is high
        if player.reputation >= 50:
            available.sort(key=lambda r: r["level"], reverse=True)

        # Pick a rumor
        rumor_data = self.rng.choice(available)
        rumor = Rumor(
            id=rumor_data["id"],
            level=RumorLevel(rumor_data["level"]),
            content=rumor_data["content"],
            clue_fragment=rumor_data.get("clue_fragment"),
            region_hint=rumor_data.get("region_hint")
        )

        # If it's a clue fragment, check if player already has it
        if rumor.clue_fragment and rumor.clue_fragment in player.collected_clues:
            # Give a different rumor instead
            other_rumors = [r for r in available
                           if r.get("clue_fragment") not in player.collected_clues]
            if other_rumors:
                rumor_data = self.rng.choice(other_rumors)
                rumor = Rumor(
                    id=rumor_data["id"],
                    level=RumorLevel(rumor_data["level"]),
                    content=rumor_data["content"],
                    clue_fragment=rumor_data.get("clue_fragment"),
                    region_hint=rumor_data.get("region_hint")
                )

        return True, rumor.content, rumor

    def collect_clue_from_rumor(self, player: Player,
                                 rumor: Rumor) -> Tuple[bool, str]:
        """Collect a treasure clue from a rumor."""
        if not rumor.clue_fragment:
            return False, "This rumor doesn't contain any treasure clues."

        if rumor.clue_fragment in player.collected_clues:
            return False, "You've already collected this clue."

        player.add_clue(rumor.clue_fragment)

        fragment = FRAGMENTS.get(rumor.clue_fragment)
        if fragment:
            return True, f"Clue discovered: {fragment.hint_text}"

        return True, "A piece of the treasure puzzle falls into place."

    def drink(self, player: Player) -> Tuple[bool, str]:
        """Buy a drink for information and reputation."""
        cost = 5

        if not player.can_afford(cost):
            return False, "You can't afford a drink."

        player.spend_gold(cost)

        # Small reputation boost sometimes
        if self.rng.random() < 0.3:
            player.reputation += 1
            return True, "The bartender shares some gossip. Reputation +1."

        return True, "You enjoy your drink but learn nothing new."

    def treat_round(self, player: Player) -> Tuple[bool, str]:
        """Treat the tavern to drinks for reputation."""
        cost = 25

        if not player.can_afford(cost):
            return False, f"You can't afford to treat everyone. Need {cost} gold."

        player.spend_gold(cost)
        reputation_gain = self.rng.randint(2, 5)
        player.reputation += reputation_gain

        return True, f"The tavern raises a toast to you! Reputation +{reputation_gain}."

    def get_clue_status(self, player: Player) -> str:
        """Get summary of collected treasure clues."""
        if not player.collected_clues:
            return "You have not discovered any treasure clues yet."

        lines = ["Collected Treasure Clues:"]
        for clue_id in player.collected_clues:
            fragment = FRAGMENTS.get(clue_id)
            if fragment:
                lines.append(f"  - {fragment.hint_text}")
            else:
                lines.append(f"  - {clue_id}")

        lines.append(f"\nClues collected: {len(player.collected_clues)}/5")
        return "\n".join(lines)