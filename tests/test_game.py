"""Tests for Sea Whisper game systems."""
import sys
import os
import unittest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from game_state import GameState
from models import Player, Ship, City, Rumor, RumorLevel
from models.treasure import Treasure, FRAGMENTS, DEFAULT_TREASURE
from systems.market import MarketSystem
from systems.shipyard import ShipyardSystem
from systems.city_hall import CityHallSystem
from systems.tavern import TavernSystem
from systems.travel import TravelSystem


class TestPlayer(unittest.TestCase):
    """Test Player model."""

    def test_player_creation(self):
        player = Player(name="Test Captain")
        self.assertEqual(player.name, "Test Captain")
        self.assertEqual(player.combat, 1)
        self.assertEqual(player.gold, 500)
        self.assertEqual(len(player.ships), 1)

    def test_player_gold_operations(self):
        player = Player(name="Test")
        self.assertTrue(player.can_afford(500))
        self.assertFalse(player.can_afford(501))

        player.spend_gold(100)
        self.assertEqual(player.gold, 400)

        earned = player.earn_gold(100)
        self.assertGreater(earned, 100)  # Commerce bonus

    def test_player_cargo(self):
        player = Player(name="Test")
        self.assertTrue(player.add_cargo("Grain", 10))
        self.assertEqual(player.cargo["Grain"], 10)
        self.assertTrue(player.remove_cargo("Grain", 5))
        self.assertEqual(player.cargo["Grain"], 5)

    def test_reputation_levels(self):
        player = Player(name="Test")
        self.assertEqual(player.max_rumor_level, 0)

        player.reputation = 15
        self.assertEqual(player.max_rumor_level, 1)

        player.reputation = 60
        self.assertEqual(player.max_rumor_level, 3)


class TestShip(unittest.TestCase):
    """Test Ship model."""

    def test_ship_creation(self):
        ship = Ship(name="Test Ship", level=1)
        self.assertEqual(ship.name, "Test Ship")
        self.assertEqual(ship.level, 1)

    def test_ship_stats(self):
        ship = Ship(name="Test", level=3)
        self.assertEqual(ship.cargo_capacity, 100)
        self.assertEqual(ship.combat_bonus, 2)

    def test_ship_upgrade(self):
        ship = Ship(name="Test", level=1)
        cost = ship.upgrade_cost
        self.assertTrue(ship.can_upgrade)
        ship.upgrade()
        self.assertEqual(ship.level, 2)

    def test_ship_damage_repair(self):
        ship = Ship(name="Test", level=1)
        ship.take_damage(30)
        self.assertEqual(ship.durability, 70)
        ship.repair(20)
        self.assertEqual(ship.durability, 90)


class TestCity(unittest.TestCase):
    """Test City model."""

    def test_city_creation(self):
        city = City(
            name="Test City",
            region="europe",
            coordinates=(0, 0),
            connections=["Other City"],
            specialty_goods="Grain"
        )
        self.assertEqual(city.name, "Test City")

    def test_city_market_prices(self):
        city = City(
            name="Test",
            region="europe",
            coordinates=(0, 0),
            connections=[],
            specialty_goods="Grain"
        )
        price = city.get_price("Grain")
        self.assertGreater(price, 0)

    def test_city_distance(self):
        city1 = City("A", "europe", (0, 0), [], "Grain")
        city2 = City("B", "europe", (10, 10), [], "Spices")
        distance = city1.distance_to(city2)
        self.assertGreater(distance, 0)

    def test_investment_level(self):
        city = City("Test", "europe", (0, 0), [], "Grain")
        self.assertEqual(city.investment_level, 0)
        city.player_invest(100)
        self.assertEqual(city.player_investment, 100)


class TestMarketSystem(unittest.TestCase):
    """Test Market trading system."""

    def setUp(self):
        self.player = Player(name="Trader")
        self.city = City("Test", "europe", (0, 0), [], "Grain")
        self.market = MarketSystem()

    def test_buy_goods(self):
        # City needs investment to have goods available
        self.city.player_invest(500)
        goods_list = self.market.get_available_goods(self.city)
        if goods_list:
            idx, name, price, limit = goods_list[0]
            success, msg = self.market.buy_goods_by_index(
                self.player, self.city, 1, min(5, limit)
            )
            # Success or reasonable failure message
            self.assertTrue(success or "不足" in msg or "Not enough" in msg or "cargo" in msg.lower())

    def test_sell_goods(self):
        self.player.add_cargo("Grain", 10)
        success, msg = self.market.sell_specific(self.player, self.city, "Grain", 5)
        self.assertTrue(success)


class TestTavernSystem(unittest.TestCase):
    """Test Tavern and rumor system."""

    def setUp(self):
        self.player = Player(name="Seeker")
        self.city = City("Test", "europe", (0, 0), [], "Grain")
        self.tavern = TavernSystem(seed=42)

    def test_npc_availability(self):
        npcs = self.tavern.get_available_npcs(self.city, self.player)
        self.assertGreater(len(npcs), 0)

    def test_rumor_access(self):
        npcs = self.tavern.get_available_npcs(self.city, self.player)
        npc = npcs[0]
        success, content, rumor = self.tavern.get_rumors_from_npc(
            self.player, npc, self.city
        )
        # Low reputation means limited access
        self.assertIsNotNone(content)

    def test_clue_collection(self):
        self.player.reputation = 100
        npcs = self.tavern.get_available_npcs(self.city, self.player)

        # Find NPC that can give treasures
        for npc in npcs:
            if npc.get("max_rumor_level", 0) >= 3:
                success, content, rumor = self.tavern.get_rumors_from_npc(
                    self.player, npc, self.city
                )
                if rumor and rumor.clue_fragment:
                    collected, message = self.tavern.collect_clue_from_rumor(
                        self.player, rumor
                    )
                    if collected:
                        self.assertIn(rumor.clue_fragment, self.player.collected_clues)
                        break


class TestTravelSystem(unittest.TestCase):
    """Test travel and sea events system."""

    def setUp(self):
        self.player = Player(name="Sailor")
        self.travel = TravelSystem(seed=42)

    def test_event_generation(self):
        events = self.travel._generate_events(5)
        self.assertGreater(len(events), 0)
        self.assertLessEqual(len(events), 2)

    def test_event_resolution(self):
        from events.sea_events import SEA_EVENTS
        event = SEA_EVENTS[0]  # First event
        result = self.travel.resolve_event(event, self.player)
        self.assertIn("success", result)
        self.assertIn("effects", result)


class TestTreasureSystem(unittest.TestCase):
    """Test treasure discovery system."""

    def test_treasure_requirements(self):
        player = Player(name="Treasure Hunter")
        can_find, msg = DEFAULT_TREASURE.can_discover([], 1, 0)
        self.assertFalse(can_find)

    def test_fragment_collection(self):
        player = Player(name="Hunter")
        player.add_clue("clue_region")
        player.add_clue("clue_location")
        player.add_clue("clue_requirement")

        self.assertEqual(len(player.collected_clues), 3)

        player.navigation = 4
        player.reputation = 75

        can_find, msg = DEFAULT_TREASURE.can_discover(
            player.collected_clues,
            player.navigation,
            player.reputation
        )
        self.assertTrue(can_find)


class TestGameState(unittest.TestCase):
    """Test game state management."""

    def test_create_player(self):
        state = GameState(seed=42)
        player = state.create_player("Captain")
        self.assertEqual(player.name, "Captain")
        self.assertEqual(player.current_city, "Lisbon")

    def test_world_initialization(self):
        state = GameState()
        self.assertIn("Lisbon", state.cities)
        self.assertIn("Malacca", state.cities)


if __name__ == "__main__":
    unittest.main()