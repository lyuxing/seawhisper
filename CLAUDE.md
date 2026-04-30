# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Sea Whisper is a voice-driven narrative sailing simulation game. Players travel between cities,
trade goods, upgrade ships, gather rumors in taverns, and collect treasure clues to discover
a legendary hidden treasure.

## Running the Game

```bash
# Standard gameplay
python3 -m src.main

# With deterministic seed (for debugging/testing)
python3 -m src.main --seed 42
```

## Running Tests

```bash
python3 tests/test_game.py
```

## Architecture

The codebase follows a clean modular architecture:

```
src/
├── main.py           # CLI game loop (entry point)
├── game_state.py     # Central state management & persistence
├── models/           # Pure data models (no game logic)
│   ├── player.py     # Player stats, cargo, ships, clues
│   ├── ship.py       # Ship stats and upgrade mechanics
│   ├── city.py       # City market prices and connections
│   ├── goods.py      # Trade goods catalog
│   ├── rumor.py      # Rumor levels and clue fragments
│   └── treasure.py   # Treasure discovery requirements
├── systems/          # Game systems (contain all logic)
│   ├── market.py     # Trading system
│   ├── shipyard.py   # Ship purchase/upgrade/repair
│   ├── city_hall.py  # Investment and training
│   ├── tavern.py     # Rumor gathering and clue collection
│   ├── travel.py     # Sea events and navigation
│   └── treasure.py   # Treasure discovery system
├── events/           # Event definitions
│   └── sea_events.py # Random sea encounter templates
└── narrative/        # Flavor text generation
    └── generator.py # AI narrative stub (optional layer)
```

## Key Design Patterns

1. **Separation of Logic and Data**: Models are pure dataclasses. All game logic lives in `systems/`.
2. **State Centralization**: `GameState` is the single source of truth, handles persistence.
3. **Optional Narrative Layer**: The `NarrativeGenerator` can be swapped for AI-generated text.
4. **Deterministic Randomness**: Optional seed parameter for reproducible testing.

## Game Loop Flow

1. Enter city → Show menu (Market/Shipyard/City Hall/Tavern/Travel)
2. Take action → Update state → Return result
3. Travel → Generate events → Resolve → Update state
4. Check for treasure discovery conditions
5. Repeat

## Win Condition

Player discovers treasure when:
- Collected 3+ treasure clues from taverns
- Navigation skill >= 4
- Reputation >= 75
- Currently in Malacca

## Modifying the Game

- **Add new goods**: Edit `DEFAULT_GOODS` in `models/goods.py`
- **Add new cities**: Edit `_initialize_world()` in `game_state.py`
- **Add new sea events**: Edit `SEA_EVENTS` in `events/sea_events.py`
- **Add new rumors**: Edit `RUMOR_POOL` in `models/rumor.py`
- **Balance economy**: Adjust `REGION_MODIFIERS` in `models/city.py`