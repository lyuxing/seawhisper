"""Sea event definitions."""
from dataclasses import dataclass
from typing import Optional, List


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
    # Pirate encounters (combat checks)
    SeaEvent("pirate", "Pirates spotted on the horizon!", 3, "combat", 6),
    SeaEvent("pirate", "A pirate ship approaches with hostile intent!", 4, "combat", 8),
    SeaEvent("pirate", "Raiders flying no colors attack!", 5, "combat", 10),
    SeaEvent("pirate", "Pirates attempt to board your vessel!", 3, "combat", 5),

    # Storms (navigation checks)
    SeaEvent("storm", "Dark clouds gather - a storm approaches!", 3, "navigation", 5),
    SeaEvent("storm", "A fierce tempest batters your ships!", 4, "navigation", 7),
    SeaEvent("storm", "Hurricane-force winds threaten to capsize you!", 5, "navigation", 9),
    SeaEvent("storm", "Lightning strikes the sea around you!", 3, "navigation", 4),

    # Fog (navigation checks)
    SeaEvent("fog", "Thick fog engulfs your fleet.", 2, "navigation", 4),
    SeaEvent("fog", "You can barely see past the bow of your ship.", 2, "navigation", 3),

    # Merchant encounters (commerce checks)
    SeaEvent("merchant", "A friendly merchant vessel approaches.", 1, "commerce", 3),
    SeaEvent("merchant", "Traders offer to exchange goods.", 2, "commerce", 4),

    # Passive events (no check required)
    SeaEvent("calm", "The wind dies completely. Days drift by...", 1, None, 0),
    SeaEvent("cargo", "Floating debris spotted - cargo from a wrecked ship!", 1, None, 0),
    SeaEvent("whale", "A massive whale surfaces near your ship!", 1, None, 0),
    SeaEvent("dolphin", "A pod of dolphins guides your way.", 1, None, 0),
    SeaEvent("shipwreck", "You pass the remains of a sunken vessel.", 1, None, 0),
    SeaEvent("seabirds", "Flocks of seabirds indicate land nearby.", 1, None, 0),
    SeaEvent("stars", "The night sky is breathtakingly clear.", 1, None, 0),
]