"""Narrative layer for generating flavor text."""
from typing import Callable, Optional, Any
from dataclasses import dataclass
import random


@dataclass
class NarrativeContext:
    """Context for narrative generation."""
    event_type: str
    success: bool
    player_name: str
    ship_names: list
    gold_change: int = 0
    damage_taken: int = 0
    reputation_change: int = 0


class NarrativeGenerator:
    """Generates narrative flavor text for game events."""

    def __init__(self, seed: Optional[int] = None):
        self.rng = random.Random(seed)

    def generate(self, context: NarrativeContext) -> str:
        """Generate narrative text based on context."""
        generator = self._get_generator(context.event_type)
        return generator(context)

    def _get_generator(self, event_type: str) -> Callable:
        """Get the appropriate narrative generator for an event type."""
        generators = {
            "pirate": self._pirate_narrative,
            "storm": self._storm_narrative,
            "fog": self._fog_narrative,
            "merchant": self._merchant_narrative,
            "cargo": self._cargo_narrative,
            "calm": self._calm_narrative,
            "whale": self._whale_narrative,
            "dolphin": self._dolphin_narrative,
            "shipwreck": self._shipwreck_narrative,
            "seabirds": self._seabirds_narrative,
            "stars": self._stars_narrative,
        }
        return generators.get(event_type, self._default_narrative)

    def _pirate_narrative(self, ctx: NarrativeContext) -> str:
        if ctx.success:
            templates = [
                f"Captain {ctx.player_name} rallies the crew! The pirates are driven off "
                f"after a fierce battle. You claim {ctx.gold_change} gold in plunder.",
                f"Your skilled combat turns the tide. The pirate captain surrenders, "
                f"handing over {ctx.gold_change} gold before fleeing.",
                f"The crew of {ctx.ship_names[0] if ctx.ship_names else 'your ship'} "
                f"fights bravely. Victory brings {ctx.gold_change} gold!",
            ]
        else:
            templates = [
                f"Despite your efforts, the pirates overwhelm your defenses. "
                f"They take {abs(ctx.gold_change)} gold and damage your ship.",
                f"The battle turns against you. You lose {abs(ctx.gold_change)} gold "
                f"and your hull takes {ctx.damage_taken} damage.",
                f"Outmaneuvered by the pirates, you're forced to pay {abs(ctx.gold_change)} "
                f"gold to escape with your lives.",
            ]
        return self.rng.choice(templates)

    def _storm_narrative(self, ctx: NarrativeContext) -> str:
        if ctx.success:
            templates = [
                f"Captain {ctx.player_name}'s navigation expertise guides the fleet "
                f"through the tempest unscathed.",
                f"You read the weather patterns perfectly, finding safe passage "
                f"through the storm's fury.",
                f"The crew works through the night, and your steady hand brings "
                f"the ships through safely.",
            ]
        else:
            templates = [
                f"The storm is too fierce! Your ship takes {ctx.damage_taken} damage "
                f"before you find calmer waters.",
                f"Lightning and waves batter your vessel. {ctx.damage_taken} damage "
                f"is dealt to your hull.",
                f"Despite your best efforts, the tempest inflicts {ctx.damage_taken} "
                f"damage before passing.",
            ]
        return self.rng.choice(templates)

    def _fog_narrative(self, ctx: NarrativeContext) -> str:
        if ctx.success:
            templates = [
                "Your navigational skills guide you through the fog unerringly.",
                "The stars peek through briefly, allowing you to chart your course.",
                "Your experience in these waters helps you maintain direction.",
            ]
        else:
            templates = [
                "The fog disorients you, adding days to your journey.",
                "You sail in circles for hours before the mist clears.",
                "Land appears unexpectedly - you've drifted off course.",
            ]
        return self.rng.choice(templates)

    def _merchant_narrative(self, ctx: NarrativeContext) -> str:
        if ctx.success:
            templates = [
                f"A profitable exchange! You earn {ctx.gold_change} gold from the traders.",
                f"The merchant captain is impressed by your business acumen. "
                f"+{ctx.gold_change} gold.",
                f"You negotiate an excellent deal, gaining {ctx.gold_change} gold.",
            ]
        else:
            templates = [
                "The merchants drive a hard bargain - no deal is reached.",
                "Your haggling goes nowhere, and the merchant vessel sails on.",
                "They're not interested in your cargo today.",
            ]
        return self.rng.choice(templates)

    def _cargo_narrative(self, ctx: NarrativeContext) -> str:
        templates = [
            f"Among the floating debris, you find {ctx.gold_change} gold worth of salvage!",
            f"Someone's loss is your gain. You recover {ctx.gold_change} gold in goods.",
            f"The wreck yields {ctx.gold_change} gold in recoverable cargo.",
        ]
        return self.rng.choice(templates)

    def _calm_narrative(self, ctx: NarrativeContext) -> str:
        templates = [
            "The sea is like glass. You drift for an extra day, waiting for wind.",
            "No breeze fills your sails. The crew grows restless.",
            "An eerie calm settles over the ocean. Time seems to slow.",
        ]
        return self.rng.choice(templates)

    def _whale_narrative(self, ctx: NarrativeContext) -> str:
        templates = [
            f"A magnificent whale breaches near {ctx.ship_names[0] if ctx.ship_names else 'your ship'}! "
            f"The crew watches in awe.",
            "The ancient creature surfaces, eyeing your ship before diving deep.",
            "A pod of whales accompanies your ship for a league before departing.",
        ]
        return self.rng.choice(templates)

    def _dolphin_narrative(self, ctx: NarrativeContext) -> str:
        templates = [
            "Playful dolphins race alongside your bow, guiding you toward calmer waters.",
            "The pod's presence brings good fortune - your crew's spirits lift.",
            "Dolphins leap in the spray, a sign of fair sailing ahead.",
        ]
        return self.rng.choice(templates)

    def _shipwreck_narrative(self, ctx: NarrativeContext) -> str:
        templates = [
            "A grim reminder of the sea's dangers. You sail past in silence.",
            "Broken timbers and tattered sails mark a sailor's final resting place.",
            "The wreck is old, its cargo long claimed by the deep.",
        ]
        return self.rng.choice(templates)

    def _seabirds_narrative(self, ctx: NarrativeContext) -> str:
        templates = [
            "Birds circle overhead - land must be near!",
            "The navigator spots seabirds diving. 'Land within a day's sail!'",
            "A good omen - seabirds mean you're on the right course.",
        ]
        return self.rng.choice(templates)

    def _stars_narrative(self, ctx: NarrativeContext) -> str:
        templates = [
            "The stars shine brilliantly, making navigation easy.",
            "A perfect night for sailing. The navigator takes careful readings.",
            "Under this canopy of stars, you feel the ancient call of the sea.",
        ]
        return self.rng.choice(templates)

    def _default_narrative(self, ctx: NarrativeContext) -> str:
        if ctx.success:
            return "Your skills carry you through the challenge."
        return "The situation tests your abilities, but you survive."


def create_narrative_generator(seed: Optional[int] = None) -> NarrativeGenerator:
    """Factory function for narrative generator."""
    return NarrativeGenerator(seed)