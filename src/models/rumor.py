"""Rumor system for treasure clues."""
from dataclasses import dataclass
from typing import List, Optional
from enum import IntEnum


class RumorLevel(IntEnum):
    """Rumor quality levels based on reputation."""
    CASUAL = 0      # gossip, flavor text
    TRADE = 1       # market tips
    DANGER = 2     # sea hazards, pirate info
    FRAGMENT = 3    # treasure clue fragment
    PRECISE = 4     # precise treasure hint


@dataclass
class Rumor:
    """A rumor that can provide information or treasure clues."""
    id: str
    level: RumorLevel
    content: str
    clue_fragment: Optional[str] = None  # ID of treasure fragment if applicable
    region_hint: Optional[str] = None    # General region hint
    consumed: bool = False

    def can_access(self, player_reputation: int) -> bool:
        """Check if player has enough reputation to access this rumor."""
        max_level = 0
        if player_reputation >= 100:
            max_level = 4
        elif player_reputation >= 50:
            max_level = 3
        elif player_reputation >= 25:
            max_level = 2
        elif player_reputation >= 10:
            max_level = 1
        return self.level <= max_level

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "level": int(self.level),
            "content": self.content,
            "clue_fragment": self.clue_fragment,
            "region_hint": self.region_hint,
            "consumed": self.consumed
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Rumor":
        return cls(
            id=data["id"],
            level=RumorLevel(data["level"]),
            content=data["content"],
            clue_fragment=data.get("clue_fragment"),
            region_hint=data.get("region_hint"),
            consumed=data.get("consumed", False)
        )


# Pre-defined rumors for the game
RUMOR_POOL: List[dict] = [
    # Level 0 - Casual talk
    {"id": "rumor_001", "level": 0, "content": "The weather has been fine lately. Good sailing conditions."},
    {"id": "rumor_002", "level": 0, "content": "I hear the tavern keeper has the best wine in port."},
    {"id": "rumor_003", "level": 0, "content": "Ships from the east bring strange spices these days."},

    # Level 1 - Trade rumors
    {"id": "rumor_010", "level": 1, "content": "Spices sell well in European ports. They're rare here.",
     "region_hint": "asia"},
    {"id": "rumor_011", "level": 1, "content": "Silk from the east fetches high prices in Lisbon.",
     "region_hint": "asia"},
    {"id": "rumor_012", "level": 1, "content": "Wine and grain trade is always steady business."},

    # Level 2 - Danger info
    {"id": "rumor_020", "level": 2, "content": "Pirates have been sighted near the straits. Best travel armed.",
     "region_hint": "mediterranean"},
    {"id": "rumor_021", "level": 2, "content": "Storms are common in the open ocean. Navigation skill helps."},
    {"id": "rumor_022", "level": 2, "content": "There are safer routes through the islands if you know the way."},

    # Level 3 - Treasure fragments
    {"id": "rumor_030", "level": 3, "content": "Legend speaks of a great treasure hidden in the Far East.",
     "clue_fragment": "clue_region", "region_hint": "asia"},
    {"id": "rumor_031", "level": 3, "content": "The treasure is said to lie in coastal waters, near ancient trading posts.",
     "clue_fragment": "clue_location"},
    {"id": "rumor_032", "level": 3, "content": "Only skilled navigators can find the hidden path. You'll need experience.",
     "clue_fragment": "clue_requirement"},

    # Level 4 - Precise hints
    {"id": "rumor_040", "level": 4, "content": "The treasure awaits in the waters near Malacca. Seek the ancient isle.",
     "clue_fragment": "clue_precise", "region_hint": "malacca"},
    {"id": "rumor_041", "level": 4, "content": "You must have navigation level 4 or higher to navigate those treacherous waters.",
     "clue_fragment": "clue_final"}
]