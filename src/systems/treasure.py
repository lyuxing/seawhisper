"""Treasure discovery system."""
from typing import Tuple, Optional
try:
    from ..models.player import Player
    from ..models.treasure import Treasure, FRAGMENTS
except ImportError:
    from models.player import Player
    from models.treasure import Treasure, FRAGMENTS


class TreasureSystem:
    """Manages treasure discovery and clue requirements."""

    def __init__(self, treasure: Treasure):
        self.treasure = treasure
        self.fragments = FRAGMENTS

    def check_discovery_requirements(self, player: Player) -> Tuple[bool, str]:
        """Check if player meets all requirements."""
        return self.treasure.can_discover(
            player.collected_clues,
            player.navigation,
            player.reputation
        )

    def get_fragment_by_id(self, fragment_id: str) -> Optional[dict]:
        """Get fragment details by ID."""
        fragment = self.fragments.get(fragment_id)
        if fragment:
            return fragment.to_dict()
        return None

    def get_pending_fragments(self, player: Player) -> list:
        """Get fragments player hasn't collected yet."""
        pending = []
        for frag_id in self.treasure.required_fragments:
            if frag_id not in player.collected_clues:
                fragment = self.fragments.get(frag_id)
                if fragment:
                    pending.append({
                        "id": frag_id,
                        "type": fragment.fragment_type.value,
                        "hint": fragment.hint_text
                    })
        return pending

    def get_progress_report(self, player: Player) -> dict:
        """Generate a progress report for treasure hunt."""
        collected = [f for f in self.treasure.required_fragments
                     if f in player.collected_clues]

        can_discover, message = self.check_discovery_requirements(player)

        return {
            "clues_collected": len(collected),
            "clues_needed": 3,
            "total_fragments": len(self.treasure.required_fragments),
            "navigation_required": self.treasure.required_navigation,
            "reputation_required": self.treasure.required_reputation,
            "can_discover": can_discover,
            "message": message,
            "destination": self.treasure.target_city
        }

    def attempt_discovery(self, player: Player) -> Tuple[bool, int, str]:
        """Attempt to discover the treasure."""
        can_find, message = self.check_discovery_requirements(player)

        if not can_find:
            return False, 0, message

        # Check if in correct location
        if player.current_city != self.treasure.target_city:
            return False, 0, f"You must be in {self.treasure.target_city} to find the treasure."

        reward = self.treasure.discover()
        player.gold += reward
        player.treasure_unlocked = True
        player.reputation += 50

        return True, reward, f"You discover {self.treasure.name}! +{reward} gold and +50 reputation!"


# Helper to get combined fragment descriptions for UI
def get_fragment_description(fragment_id: str) -> str:
    """Get human-readable description of a fragment."""
    fragment = FRAGMENTS.get(fragment_id)
    if fragment:
        return f"[{fragment.fragment_type.value.upper()}] {fragment.hint_text}"
    return f"Unknown fragment: {fragment_id}"