# Sea Whisper

A voice-driven narrative sailing simulation game.

## Overview

Sea Whisper is a lightweight AI-assisted sailing RPG where players travel between cities,
trade goods, improve ships, gather rumors in taverns, and uncover treasure clues leading
to a final hidden treasure.

## Quick Start

```bash
# Run the game
python -m src.main

# Run with deterministic seed (for debugging)
python -m src.main --seed 42
```

## Game Systems

### Cities
Cities contain four facilities:
- **Market** - Buy and sell trade goods
- **Shipyard** - Purchase, upgrade, and repair ships
- **City Hall** - Invest in cities and train skills
- **Tavern** - Gather rumors and treasure clues

### Player Stats
- **Combat** - Affects pirate battle outcomes
- **Commerce** - Increases trade profits
- **Navigation** - Improves travel speed and enables treasure discovery
- **Reputation** - Unlocks higher quality tavern rumors

### Treasure Hunt
The main goal is to collect treasure clues from taverns:
1. Gain reputation through trading and exploring
2. Talk to NPCs in taverns
3. Collect clue fragments (need 3+ to unlock)
4. Achieve Navigation 4+ and Reputation 75+
5. Travel to Malacca to discover the treasure

## Architecture

```
src/
├── main.py           # CLI game loop
├── game_state.py     # State management & persistence
├── models/           # Data models
│   ├── player.py     # Player character
│   ├── ship.py       # Vessel system
│   ├── city.py       # Location modules
│   ├── goods.py      # Trade goods
│   ├── rumor.py      # Information system
│   └── treasure.py   # Discovery goals
├── systems/          # Game systems
│   ├── market.py     # Trading logic
│   ├── shipyard.py   # Ship management
│   ├── city_hall.py  # Investment & training
│   ├── tavern.py     # Rumor gathering
│   └── travel.py     # Sea events
├── events/           # Random events
│   └── sea_events.py
└── narrative/        # Flavor text generation
    └── generator.py
```

## Testing

```bash
python -m pytest tests/
# or
python tests/test_game.py
```