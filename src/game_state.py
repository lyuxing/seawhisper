"""Game state manager - central state and persistence."""
from typing import Dict, Optional, Any, List
import json
import os
import random
from datetime import datetime

try:
    from .models import Player, City, Guild, DEFAULT_GUILDS
    from .models.treasure import DEFAULT_TREASURE, FRAGMENTS
except ImportError:
    from models import Player, City, Guild, DEFAULT_GUILDS
    from models.treasure import DEFAULT_TREASURE, FRAGMENTS


class GameState:
    """Central game state management with persistence."""

    def __init__(self, seed: Optional[int] = None):
        self.player: Optional[Player] = None
        self.cities: Dict[str, City] = {}
        self.guilds: Dict[str, List[Guild]] = {}  # region -> list of guilds
        self.treasure = DEFAULT_TREASURE
        self.fragments = FRAGMENTS
        self.rng = random.Random(seed)
        self.seed = seed
        self.save_file = "data/save.json"
        self._initialize_world()

    def _initialize_world(self) -> None:
        """Initialize the game world with cities and guilds."""
        # European cities with specialties
        self.cities["Lisbon"] = City(
            name="Lisbon",
            region="europe",
            coordinates=(0, 0),
            connections=["Seville", "Marseille"],
            specialty_goods="Spices"
        )

        self.cities["Seville"] = City(
            name="Seville",
            region="europe",
            coordinates=(1, -1),
            connections=["Lisbon", "Marseille"],
            specialty_goods="Wine"
        )

        self.cities["Marseille"] = City(
            name="Marseille",
            region="europe",
            coordinates=(3, 1),
            connections=["Lisbon", "Seville", "Venice"],
            specialty_goods="Textiles"
        )

        # Mediterranean cities
        self.cities["Venice"] = City(
            name="Venice",
            region="mediterranean",
            coordinates=(5, 2),
            connections=["Marseille", "Athens"],
            specialty_goods="Silk"
        )

        self.cities["Athens"] = City(
            name="Athens",
            region="mediterranean",
            coordinates=(6, 3),
            connections=["Venice", "Cairo"],
            specialty_goods="Wine"
        )

        self.cities["Cairo"] = City(
            name="Cairo",
            region="mediterranean",
            coordinates=(7, 4),
            connections=["Athens", "Malacca"],
            specialty_goods="Spices",
            discovered=False
        )

        # Asian cities
        self.cities["Malacca"] = City(
            name="Malacca",
            region="asia",
            coordinates=(15, 8),
            connections=["Cairo"],
            specialty_goods="Porcelain",
            discovered=False
        )

        # Initialize guilds for each region
        for region, guild_list in DEFAULT_GUILDS.items():
            self.guilds[region] = [Guild(g.name, g.region, g.wealth, g.investment_strategy, g.base_investment_rate)
                                   for g in guild_list]

    def create_player(self, name: str) -> Player:
        """Create a new player."""
        self.player = Player(name=name)
        return self.player

    def get_current_city(self) -> City:
        """Get the city player is currently in."""
        if not self.player:
            raise ValueError("No player created")
        return self.cities.get(self.player.current_city)

    def get_connected_cities(self) -> list:
        """Get cities connected to current location."""
        city = self.get_current_city()
        connected = []
        for city_name in city.connections:
            if city_name in self.cities:
                connected.append(self.cities[city_name])
        for name, c in self.cities.items():
            if city.name in c.connections and c not in connected:
                connected.append(c)
        return connected

    def get_region_guilds(self, region: str) -> List[Guild]:
        """Get guilds operating in a region."""
        return self.guilds.get(region, [])

    def simulate_guild_activity(self) -> None:
        """Simulate guild investment activity in all cities."""
        for city in self.cities.values():
            if not city.discovered:
                continue

            guilds = self.get_region_guilds(city.region)
            for guild in guilds:
                total = city.total_investment
                amount = guild.decide_investment(city.name, total)
                if amount > 0:
                    guild.invest(city.name, amount)
                    city.guild_invest(guild.name, amount)

    def can_discover_city(self, city_name: str) -> bool:
        """Check if a hidden city can be discovered."""
        city = self.cities.get(city_name)
        if not city or city.discovered:
            return False

        if city_name == "Malacca":
            if not self.player:
                return False
            has_clues = len([c for c in self.player.collected_clues
                            if c in ["clue_region", "clue_precise"]]) >= 1
            has_navigation = self.player.navigation >= 3
            return has_clues and has_navigation

        if city_name == "Cairo":
            if not self.player:
                return False
            return any("asia" in str(self.fragments.get(c).content).lower()
                       for c in self.player.collected_clues
                       if c in self.fragments)

        return True

    def discover_city(self, city_name: str) -> bool:
        """Discover a hidden city."""
        if self.can_discover_city(city_name):
            self.cities[city_name].discovered = True
            return True
        return False

    def can_find_treasure(self) -> tuple[bool, str]:
        """Check if player can find the treasure."""
        if not self.player:
            return False, "No player exists"
        return self.treasure.can_discover(
            self.player.collected_clues,
            self.player.navigation,
            self.player.reputation
        )

    def find_treasure(self) -> tuple[bool, int, str]:
        """Attempt to find the treasure."""
        can_find, message = self.can_find_treasure()
        if not can_find:
            return False, 0, message

        reward = self.treasure.discover()
        self.player.gold += reward
        self.player.treasure_unlocked = True
        return True, reward, f"You discovered {self.treasure.name}! Reward: {reward} gold!"

    def update_markets(self) -> None:
        """Update all city markets and simulate guild activity."""
        for city in self.cities.values():
            if city.discovered:
                city.update_prices()

        # Guilds also trade and earn profits
        self._guild_profit_cycle()

    def _guild_profit_cycle(self) -> None:
        """Guilds earn profits from their investments."""
        for region, guilds in self.guilds.items():
            for guild in guilds:
                # Profit based on market performance
                total_invested = sum(guild.investments.values())
                profit = int(total_invested * 0.05)  # 5% return
                guild.earn_profit(profit)

    def advance_day(self, days: int = 1) -> None:
        """Advance game time."""
        if self.player:
            self.player.days_elapsed += days
            if self.player.days_elapsed % 5 == 0:
                self.update_markets()
                self.simulate_guild_activity()

    def save(self) -> bool:
        """Save game state to file."""
        data = {
            "player": self.player.to_dict() if self.player else None,
            "cities": {name: city.to_dict() for name, city in self.cities.items()},
            "guilds": {region: [g.to_dict() for g in guilds]
                       for region, guilds in self.guilds.items()},
            "treasure": {
                "discovered": self.treasure.discovered,
                "name": self.treasure.name
            },
            "saved_at": datetime.now().isoformat(),
            "seed": self.seed
        }

        os.makedirs(os.path.dirname(self.save_file), exist_ok=True)

        with open(self.save_file, "w") as f:
            json.dump(data, f, indent=2)
        return True

    def load(self) -> bool:
        """Load game state from file."""
        if not os.path.exists(self.save_file):
            return False

        with open(self.save_file, "r") as f:
            data = json.load(f)

        if data.get("player"):
            self.player = Player.from_dict(data["player"])

        for name, city_data in data.get("cities", {}).items():
            self.cities[name] = City.from_dict(city_data)

        for region, guild_data_list in data.get("guilds", {}).items():
            self.guilds[region] = [Guild.from_dict(g) for g in guild_data_list]

        self.treasure.discovered = data.get("treasure", {}).get("discovered", False)
        self.seed = data.get("seed")

        if self.seed:
            self.rng = random.Random(self.seed)

        return True

    def has_save(self) -> bool:
        """Check if a save file exists."""
        return os.path.exists(self.save_file)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize game state."""
        return {
            "player": self.player.to_dict() if self.player else None,
            "cities": {name: city.to_dict() for name, city in self.cities.items()},
            "guilds": {region: [g.to_dict() for g in guilds]
                       for region, guilds in self.guilds.items()},
            "treasure_discovered": self.treasure.discovered,
            "seed": self.seed
        }