"""Treasure system - fragments and discovery."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class FragmentType(Enum):
    REGION = "region"
    LOCATION = "location"
    REQUIREMENT = "requirement"
    PRECISE = "precise"


@dataclass
class TreasureFragment:
    """A piece of treasure location information."""
    id: str
    fragment_type: FragmentType
    content: str
    hint_text: str  # Player-facing hint

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "fragment_type": self.fragment_type.value,
            "content": self.content,
            "hint_text": self.hint_text
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TreasureFragment":
        return cls(
            id=data["id"],
            fragment_type=FragmentType(data["fragment_type"]),
            content=data["content"],
            hint_text=data["hint_text"]
        )


@dataclass
class Treasure:
    """The final treasure destination and requirements."""
    name: str
    target_city: str  # City where treasure can be discovered
    required_fragments: List[str]  # Fragment IDs needed
    required_navigation: int = 4
    required_reputation: int = 75
    discovered: bool = False
    reward_gold: int = 10000

    def can_discover(self, player_clues: List[str], player_navigation: int,
                     player_reputation: int) -> tuple[bool, str]:
        """Check if player can discover the treasure."""
        if self.discovered:
            return False, "Treasure already discovered."

        # Check navigation
        if player_navigation < self.required_navigation:
            return False, f"Navigation skill too low. Need level {self.required_navigation}."

        # Check reputation
        if player_reputation < self.required_reputation:
            return False, f"Not enough reputation. Need {self.required_reputation}."

        # Check fragments - need at least 3
        collected = [f for f in self.required_fragments if f in player_clues]
        if len(collected) < 3:
            return False, f"Need more treasure clues. Have {len(collected)}/3."

        return True, "You can discover the treasure!"

    def discover(self) -> int:
        """Mark treasure as discovered and return reward."""
        self.discovered = True
        return self.reward_gold


# Default treasure fragments
FRAGMENTS: Dict[str, TreasureFragment] = {
    "clue_region": TreasureFragment(
        id="clue_region",
        fragment_type=FragmentType.REGION,
        content="East Asia, near ancient trade routes",
        hint_text="The treasure lies somewhere in the Far East, along ancient trade routes."
    ),
    "clue_location": TreasureFragment(
        id="clue_location",
        fragment_type=FragmentType.LOCATION,
        content="Coastal waters, near a major trading port",
        hint_text="Seek coastal waters near a famous trading port of the east."
    ),
    "clue_requirement": TreasureFragment(
        id="clue_requirement",
        fragment_type=FragmentType.REQUIREMENT,
        content="Navigation level 4 required",
        hint_text="Only skilled navigators can find the path. Mastery of the seas is essential."
    ),
    "clue_precise": TreasureFragment(
        id="clue_precise",
        fragment_type=FragmentType.PRECISE,
        content="Near Malacca",
        hint_text="The treasure lies in the waters near Malacca, the great trading city."
    ),
    "clue_final": TreasureFragment(
        id="clue_final",
        fragment_type=FragmentType.PRECISE,
        content="Malacca - search the ancient isle",
        hint_text="In Malacca's harbor, seek the ancient isle where traders once gathered."
    )
}

# Default treasure
DEFAULT_TREASURE = Treasure(
    name="The Merchant King's Hoard",
    target_city="Malacca",
    required_fragments=["clue_region", "clue_location", "clue_requirement",
                        "clue_precise", "clue_final"],
    required_navigation=4,
    required_reputation=75,
    reward_gold=10000
)