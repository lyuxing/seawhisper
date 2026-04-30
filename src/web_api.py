"""
Sea Whisper Web API - Backend for voice-driven game.
"""
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import json
import os
import random

# Add src to path
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from src.game_state import GameState
    from src.systems import MarketSystem, ShipyardSystem, TavernSystem, TravelSystem
    from src.systems.automation import AutomationEngine, STRATEGY_PRESETS
    from src.narrative import create_narrative_generator, NarrativeContext
except ImportError:
    from game_state import GameState
    from systems import MarketSystem, ShipyardSystem, TavernSystem, TravelSystem
    from systems.automation import AutomationEngine, STRATEGY_PRESETS
    from narrative import create_narrative_generator, NarrativeContext

app = Flask(__name__, static_folder='../static')
CORS(app)

# Game sessions storage
sessions = {}


@app.route('/')
def index():
    """Serve the main game page."""
    return send_from_directory(app.static_folder, 'index.html')


def get_game(session_id: str) -> dict:
    """Get or create game session."""
    if session_id not in sessions:
        sessions[session_id] = {
            'state': GameState(seed=42),
            'market': MarketSystem(),
            'tavern': TavernSystem(seed=42),
            'travel': TravelSystem(seed=42),
            'engine': None,
            'lang': 'zh'
        }
    return sessions[session_id]


@app.route('/api/new_game', methods=['POST'])
def new_game():
    """Start a new game."""
    data = request.json or {}
    session_id = data.get('session_id', 'default')
    player_name = data.get('name', 'Captain')
    lang = data.get('lang', 'zh')

    game = get_game(session_id)
    game['state'].create_player(player_name)
    game['lang'] = lang

    # Unlock some goods in starting city
    city = game['state'].get_current_city()
    city.player_invest(500)

    return jsonify({
        'success': True,
        'player': {
            'name': player_name,
            'gold': game['state'].player.gold,
            'city': city.name,
            'cargo_capacity': game['state'].player.total_cargo_capacity
        },
        'city': {
            'name': city.name,
            'region': city.region,
            'investment_level': city.investment_level
        }
    })


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get current game status."""
    session_id = request.args.get('session_id', 'default')
    game = get_game(session_id)
    state = game['state']
    player = state.player
    city = state.get_current_city()

    return jsonify({
        'player': {
            'name': player.name,
            'gold': player.gold,
            'combat': player.combat,
            'commerce': player.commerce,
            'navigation': player.navigation,
            'reputation': player.reputation,
            'days': player.days_elapsed,
            'cargo': dict(player.cargo),
            'cargo_used': player.used_cargo_space,
            'cargo_capacity': player.total_cargo_capacity,
            'ships': len(player.ships),
            'clues': len(player.collected_clues),
            'city': city.name if city else None
        },
        'city': {
            'name': city.name,
            'region': city.region,
            'investment_level': city.investment_level,
            'goods_available': city.unlocked_goods_count
        }
    })


@app.route('/api/city/services', methods=['GET'])
def get_services():
    """Get available services in current city."""
    session_id = request.args.get('session_id', 'default')
    game = get_game(session_id)
    city = game['state'].get_current_city()

    return jsonify({
        'services': [
            {'id': 'market', 'name': '市场' if game['lang'] == 'zh' else 'Market', 'icon': '🏪'},
            {'id': 'tavern', 'name': '酒馆' if game['lang'] == 'zh' else 'Tavern', 'icon': '🍷'},
            {'id': 'travel', 'name': '航行' if game['lang'] == 'zh' else 'Travel', 'icon': '🗺️'},
            {'id': 'shipyard', 'name': '船坞' if game['lang'] == 'zh' else 'Shipyard', 'icon': '⚓'}
        ],
        'city': city.name
    })


@app.route('/api/market/goods', methods=['GET'])
def get_market_goods():
    """Get available goods in market."""
    session_id = request.args.get('session_id', 'default')
    game = get_game(session_id)
    city = game['state'].get_current_city()
    player = game['state'].player

    goods = game['market'].get_available_goods(city)
    goods_list = []

    for idx, name, price, limit in goods:
        goods_list.append({
            'index': idx,
            'name': name,
            'price': price,
            'limit': limit,
            'can_buy': min(limit, player.available_cargo_space, player.gold // max(1, price))
        })

    return jsonify({
        'goods': goods_list,
        'player_gold': player.gold,
        'cargo_space': player.available_cargo_space,
        'investment_level': city.investment_level
    })


@app.route('/api/market/buy', methods=['POST'])
def market_buy():
    """Buy goods from market."""
    data = request.json
    session_id = data.get('session_id', 'default')
    goods_index = data.get('index', 1)
    quantity = data.get('quantity', 1)

    game = get_game(session_id)
    player = game['state'].player
    city = game['state'].get_current_city()

    success, msg = game['market'].buy_goods_by_index(player, city, goods_index, quantity)

    return jsonify({
        'success': success,
        'message': msg,
        'gold': player.gold,
        'cargo': dict(player.cargo)
    })


@app.route('/api/market/sell', methods=['POST'])
def market_sell():
    """Sell goods to market."""
    data = request.json
    session_id = data.get('session_id', 'default')
    goods_name = data.get('name', '')
    quantity = data.get('quantity', 0)

    game = get_game(session_id)
    player = game['state'].player
    city = game['state'].get_current_city()

    success, msg = game['market'].sell_specific(player, city, goods_name, quantity)

    return jsonify({
        'success': success,
        'message': msg,
        'gold': player.gold,
        'cargo': dict(player.cargo)
    })


@app.route('/api/market/auto_trade', methods=['POST'])
def auto_trade():
    """Execute auto trade."""
    data = request.json
    session_id = data.get('session_id', 'default')

    game = get_game(session_id)
    player = game['state'].player
    city = game['state'].get_current_city()

    success, msg, summary = game['market'].auto_trade(player, city, None, 0)

    return jsonify({
        'success': success,
        'message': msg,
        'gold': player.gold,
        'cargo': dict(player.cargo)
    })


@app.route('/api/travel/destinations', methods=['GET'])
def get_destinations():
    """Get available travel destinations."""
    session_id = request.args.get('session_id', 'default')
    game = get_game(session_id)

    city = game['state'].get_current_city()
    player = game['state'].player

    # Check for newly discovered cities
    for cname, c in game['state'].cities.items():
        if not c.discovered and game['state'].can_discover_city(cname):
            c.discovered = True

    connected = game['state'].get_connected_cities()
    destinations = []

    for dest in connected[:4]:
        if dest.discovered:
            distance = city.distance_to(dest)
            days = game['travel'].calculate_travel_days(player, dest, city)

            # Calculate profit estimate
            profit = sum(dest.get_sell_price(n, distance) * q for n, q in player.cargo.items())

            destinations.append({
                'name': dest.name,
                'region': dest.region,
                'distance': distance,
                'days': days,
                'profit_estimate': profit
            })

    return jsonify({
        'destinations': destinations,
        'current_city': city.name
    })


@app.route('/api/travel/sail', methods=['POST'])
def sail():
    """Sail to destination."""
    data = request.json
    session_id = data.get('session_id', 'default')
    dest_name = data.get('destination', '')

    game = get_game(session_id)
    player = game['state'].player
    city = game['state'].get_current_city()
    dest = game['state'].cities.get(dest_name)

    if not dest or not dest.discovered:
        return jsonify({'success': False, 'message': '无效目的地'})

    distance = city.distance_to(dest)

    # Sell cargo with distance premium
    if player.cargo:
        game['market'].auto_trade(player, dest, city, distance)

    # Travel
    result = game['travel'].travel(player, dest, city)

    # Buy goods at destination
    dest.player_invest(100)
    if player.gold > 10:
        game['market'].auto_buy_only(player, dest)

    # Generate narrative for events
    events = []
    narrative = create_narrative_generator(42)
    for event in result.get('events', []):
        ctx = NarrativeContext(
            event_type=event['event'],
            success=event['success'],
            player_name=player.name,
            ship_names=[s.name for s in player.ships],
            gold_change=event['effects'].get('gold', 0),
            damage_taken=-event['effects'].get('durability', 0)
        )
        events.append({
            'type': event['event'],
            'description': event['description'],
            'success': event['success'],
            'effects': event['effects'],
            'narrative': narrative.generate(ctx)
        })

    return jsonify({
        'success': True,
        'destination': dest.name,
        'days': result['days'],
        'events': events,
        'player_gold': player.gold,
        'cargo': dict(player.cargo)
    })


@app.route('/api/tavern/npcs', methods=['GET'])
def get_npcs():
    """Get available NPCs in tavern."""
    session_id = request.args.get('session_id', 'default')
    game = get_game(session_id)

    city = game['state'].get_current_city()
    player = game['state'].player

    npcs = game['tavern'].get_available_npcs(city, player)
    npc_list = []

    for i, npc in enumerate(npcs, 1):
        npc_list.append({
            'index': i,
            'name': npc['name'],
            'description': npc['description']
        })

    return jsonify({
        'npcs': npc_list,
        'reputation': player.reputation,
        'max_rumor_level': player.max_rumor_level
    })


@app.route('/api/tavern/talk', methods=['POST'])
def tavern_talk():
    """Talk to NPC."""
    data = request.json
    session_id = data.get('session_id', 'default')
    npc_index = data.get('index', 1)

    game = get_game(session_id)
    player = game['state'].player
    city = game['state'].get_current_city()

    npcs = game['tavern'].get_available_npcs(city, player)

    if npc_index < 1 or npc_index > len(npcs):
        return jsonify({'success': False, 'message': '无效选择'})

    npc = npcs[npc_index - 1]
    success, content, rumor = game['tavern'].get_rumors_from_npc(player, npc, city)

    response = {
        'success': True,
        'npc_name': npc['name'],
        'content': content,
        'has_clue': rumor is not None and rumor.clue_fragment is not None
    }

    # Auto-collect clue if available
    if rumor and rumor.clue_fragment:
        game['tavern'].collect_clue_from_rumor(player, rumor)
        player.reputation += 2
        response['clue_collected'] = True
        response['reputation'] = player.reputation

    return jsonify(response)


@app.route('/api/tavern/drink', methods=['POST'])
def tavern_drink():
    """Buy a drink at tavern."""
    data = request.json
    session_id = data.get('session_id', 'default')

    game = get_game(session_id)
    player = game['state'].player

    success, msg = game['tavern'].drink(player)

    return jsonify({
        'success': success,
        'message': msg,
        'gold': player.gold,
        'reputation': player.reputation
    })


@app.route('/api/clues', methods=['GET'])
def get_clues():
    """Get collected treasure clues."""
    session_id = request.args.get('session_id', 'default')
    game = get_game(session_id)
    player = game['state'].player

    from models.treasure import FRAGMENTS

    clues = []
    for i, clue_id in enumerate(player.collected_clues, 1):
        frag = FRAGMENTS.get(clue_id)
        if frag:
            clues.append({
                'index': i,
                'id': clue_id,
                'hint': frag.hint_text
            })

    can_find, msg = game['state'].can_find_treasure()

    return jsonify({
        'clues': clues,
        'total': len(player.collected_clues),
        'can_find_treasure': can_find,
        'treasure_message': msg
    })


@app.route('/api/treasure/find', methods=['POST'])
def find_treasure():
    """Attempt to find treasure."""
    data = request.json
    session_id = data.get('session_id', 'default')

    game = get_game(session_id)
    player = game['state'].player

    can_find, msg = game['state'].can_find_treasure()

    if not can_find:
        return jsonify({
            'success': False,
            'message': msg
        })

    success, reward, msg = game['state'].find_treasure()

    return jsonify({
        'success': success,
        'reward': reward,
        'message': msg,
        'gold': player.gold
    })


@app.route('/api/audio/events', methods=['GET'])
def get_audio_events():
    """Get audio event definitions for frontend."""
    return jsonify({
        'events': {
            'enter_city': {
                'type': 'music',
                'style': 'port',
                'description': '进入城市港口音乐'
            },
            'sail': {
                'type': 'music',
                'style': 'sailing',
                'description': '航海音乐'
            },
            'storm': {
                'type': 'sfx',
                'style': 'storm',
                'description': '暴风雨音效'
            },
            'pirate': {
                'type': 'sfx',
                'style': 'battle',
                'description': '海盗战斗音效'
            },
            'trade': {
                'type': 'sfx',
                'style': 'coins',
                'description': '交易完成'
            },
            'clue_found': {
                'type': 'sfx',
                'style': 'discovery',
                'description': '发现线索'
            },
            'treasure': {
                'type': 'music',
                'style': 'victory',
                'description': '找到宝藏'
            }
        }
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
