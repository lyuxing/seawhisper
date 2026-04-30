"""Game systems package."""
from .market import MarketSystem
from .shipyard import ShipyardSystem
from .city_hall import CityHallSystem
from .tavern import TavernSystem
from .travel import TravelSystem
from .treasure import TreasureSystem
from .automation import AutoMode, AutoSettings, AutomationEngine, StrategyProfile, STRATEGY_PRESETS

__all__ = [
    "MarketSystem", "ShipyardSystem", "CityHallSystem",
    "TavernSystem", "TravelSystem", "TreasureSystem",
    "AutoMode", "AutoSettings", "AutomationEngine",
    "StrategyProfile", "STRATEGY_PRESETS"
]