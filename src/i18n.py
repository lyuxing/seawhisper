"""Internationalization system for Sea Whisper."""
from typing import Dict

# Language codes
LANG_EN = "en"
LANG_ZH = "zh"

# All UI strings - Simplified menus (max 4 options)
STRINGS: Dict[str, Dict[str, str]] = {
    "en": {
        # Title
        "title": """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║       🌊  S E A   W H I S P E R  🌊                         ║
║                                                              ║
║     A Voice-Driven Narrative Sailing Simulation              ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""",
        "victory": """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║       🏆  V I C T O R Y !  🏆                               ║
║                                                              ║
║   You have discovered the legendary treasure!                ║
║   Your name will be remembered throughout the seas!          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""",
        # Language selection
        "select_language": "Select Language / 选择语言:",
        "lang_en": "1. English",
        "lang_zh": "2. 中文",

        # New game
        "new_game": "--- New Game ---",
        "enter_name": "Enter your captain's name: ",
        "welcome": "Welcome, Captain {name}!",
        "intro": "Your journey begins in Lisbon, a great port city of Europe.",
        "goal": "Seek fortune, gather rumors, and discover the legendary treasure...",

        # Save game
        "load_save": "Load saved game? (y/n): ",
        "game_loaded": "Game loaded successfully!",
        "load_failed": "Failed to load save. Starting new game.",
        "save_success": "Game saved successfully!",
        "save_failed": "Failed to save game.",
        "save_exit": "Save before exiting? (y/n/cancel): ",
        "saved_goodbye": "Game saved. Goodbye, Captain!",
        "goodbye": "Goodbye, Captain!",

        # Status line
        "status_line": "💰 {gold}  |  📅 {day}  |  ⭐ {rep}",
        "stats_line": "⚔️{combat}  💼{commerce}  🧭{navigation}  📦{cargo}",

        # Main city menu (4 options)
        "city_menu_title": "📍 {city} ({region})",
        "city_menu_1": "1. 🏪 Market",
        "city_menu_2": "2. 🍷 Tavern",
        "city_menu_3": "3. 🗺️  Travel",
        "city_menu_4": "4. 📊 More (Shipyard/Status/Save)",
        "invalid_choice": "Invalid choice. Enter 1-4.",

        # Extended menu (More options)
        "more_menu_title": "📊 MORE OPTIONS",
        "more_menu_1": "1. ⚓ Shipyard",
        "more_menu_2": "2. 🏛️  City Hall",
        "more_menu_3": "3. 📊 Status",
        "more_menu_4": "4. 💾 Save & Back",

        # Market menu (4 options)
        "market_title": "🏪 MARKET - {city}",
        "market_info": "Investment: {level}/4 ({ratio}%) | Goods: {goods}/4",
        "market_1": "1. 🛒 Buy Goods",
        "market_2": "2. 💰 Sell Goods",
        "market_3": "3. 📦 View Cargo",
        "market_4": "4. 🔙 Back",
        "goods_header": "No. Goods          Price  Limit",
        "goods_line": "{i}.   {name:<12} {price:>5}  {limit:>5}",
        "buy_prompt": "Buy (1-{max}): ",
        "qty_prompt": "Quantity (1-{max}): ",
        "cant_afford": "Not enough gold. Need {cost}, have {gold}.",
        "no_space": "Not enough cargo space.",
        "cargo_hold": "📦 Cargo ({used}/{total})",
        "cargo_empty": "Cargo hold is empty.",
        "cargo_line": "  {name}: {qty}",
        "sell_prompt": "Sell (name): ",
        "dont_have": "You don't have {goods}.",

        # Shipyard menu (4 options)
        "shipyard_title": "⚓ SHIPYARD - {city}",
        "shipyard_1": "1. 🛒 Buy Ship",
        "shipyard_2": "2. 🔧 Repair Fleet",
        "shipyard_3": "3. 📊 View Fleet",
        "shipyard_4": "4. 🔙 Back",
        "ship_header": "No. Name              Level  Cost",
        "ship_line": "{i}.   {name:<14} {level:>5}  {cost:>6}",
        "fleet_title": "🚢 Your Fleet ({count}/5)",
        "fleet_line": "{i}. {name} Lv.{level} | HP:{hp}/{max_hp}",
        "max_ships": "You have 5 ships (maximum).",
        "repair_prompt": "Repair (a)ll or (s)elect: ",
        "repaired": "Repaired {count} ships for {cost} gold.",
        "all_full": "All ships at full durability.",

        # City Hall menu (4 options)
        "cityhall_title": "🏛️  CITY HALL - {city}",
        "investment_info": "Your Share: {ratio}% | Level: {level}/4",
        "guild_info": "Guilds: {guilds}",
        "cityhall_1": "1. 💰 Invest ({cost} gold)",
        "cityhall_2": "2. 📚 Train Skills",
        "cityhall_3": "3. 📊 View Guilds",
        "cityhall_4": "4. 🔙 Back",
        "invest_success": "Invested {amount} gold. Now at {ratio}% (Level {level}).",
        "train_header": "Skill Training:",
        "train_line": "{i}. {name}: Lv.{current} → {next} ({cost} gold)",
        "train_prompt": "Train (1-3): ",
        "trained": "{skill} upgraded to level {level}!",

        # Tavern menu (4 options)
        "tavern_title": "🍷 TAVERN - {city}",
        "rumor_level": "Max Rumor Level: {level}",
        "tavern_1": "1. 💬 Talk to NPCs",
        "tavern_2": "2. 🍺 Buy Drink (5g)",
        "tavern_3": "3. 🗝️ View Clues",
        "tavern_4": "4. 🔙 Back",
        "npc_header": "NPCs:",
        "npc_line": "{i}. {name} - {desc}",
        "npc_prompt": "Talk to (1-{max}): ",
        "npc_says": '{name}: "{content}"',
        "collect_clue": "Collect this clue? (y/n): ",
        "clue_found": "Clue discovered: {hint}",
        "clue_status": "🗝️ Clues: {count}/5",
        "clue_list": "{i}. {hint}",

        # Travel menu (4 options + cancel)
        "travel_title": "🗺️  TRAVEL FROM {city}",
        "dest_header": "Destinations:",
        "dest_line": "{i}. {name} ({region}) - {days} days",
        "dest_prompt": "Go to (1-{max}, 0=cancel): ",
        "no_dest": "No destinations available.",
        "sailing": "⚓ Setting sail for {dest}...",
        "voyage_complete": "VOYAGE COMPLETE: {days} days at sea",
        "event_line": "🌊 {desc}",
        "effect_gold": "💰 Gold: {change}",
        "effect_damage": "⚔️ Damage: {damage}",
        "effect_rep": "⭐ Rep: {change}",
        "arrived": "📍 Arrived at {city}!",

        # Regions
        "region_europe": "Europe",
        "region_mediterranean": "Mediterranean",
        "region_asia": "Asia",

        # Misc
        "press_enter": "Press Enter to continue...",
        "thanks_playing": "Thank you for playing Sea Whisper!",
    },
    "zh": {
        # Title
        "title": """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║       🌊  海 洋 低 语  🌊                                   ║
║                                                              ║
║          语音驱动叙事航海模拟游戏                             ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""",
        "victory": """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║       🏆  胜 利 !  🏆                                       ║
║                                                              ║
║   你发现了传说中的宝藏！                                     ║
║   你的名字将传遍四海！                                       ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""",
        # Language selection
        "select_language": "选择语言 / Select Language:",
        "lang_en": "1. English",
        "lang_zh": "2. 中文",

        # New game
        "new_game": "--- 新游戏 ---",
        "enter_name": "请输入船长名字: ",
        "welcome": "欢迎, {name} 船长!",
        "intro": "你的旅程从里斯本开始，欧洲伟大的港口城市。",
        "goal": "追寻财富，收集传闻，发现传说中的宝藏...",

        # Save game
        "load_save": "加载存档? (y/n): ",
        "game_loaded": "游戏加载成功!",
        "load_failed": "加载失败，开始新游戏。",
        "save_success": "游戏保存成功!",
        "save_failed": "保存失败。",
        "save_exit": "退出前保存? (y/n/cancel): ",
        "saved_goodbye": "游戏已保存，再见，船长!",
        "goodbye": "再见，船长!",

        # Status line
        "status_line": "💰 {gold}  |  📅 {day}  |  ⭐ {rep}",
        "stats_line": "⚔️{combat}  💼{commerce}  🧭{navigation}  📦{cargo}",

        # Main city menu (4 options)
        "city_menu_title": "📍 {city} ({region})",
        "city_menu_1": "1. 🏪 市场",
        "city_menu_2": "2. 🍷 酒馆",
        "city_menu_3": "3. 🗺️  航行",
        "city_menu_4": "4. 📊 更多 (船坞/状态/存档)",
        "invalid_choice": "无效选择，请输入 1-4。",

        # Extended menu (More options)
        "more_menu_title": "📊 更多选项",
        "more_menu_1": "1. ⚓ 船坞",
        "more_menu_2": "2. 🏛️  市政厅",
        "more_menu_3": "3. 📊 状态",
        "more_menu_4": "4. 💾 存档返回",

        # Market menu (4 options)
        "market_title": "🏪 市场 - {city}",
        "market_info": "投资: {level}/4 ({ratio}%) | 商品: {goods}/4",
        "market_1": "1. 🛒 购买商品",
        "market_2": "2. 💰 出售商品",
        "market_3": "3. 📦 查看货舱",
        "market_4": "4. 🔙 返回",
        "goods_header": "编号 商品          价格  限额",
        "goods_line": "{i}.   {name:<10} {price:>5}  {limit:>5}",
        "buy_prompt": "购买 (1-{max}): ",
        "qty_prompt": "数量 (1-{max}): ",
        "cant_afford": "金币不足。需要 {cost}，现有 {gold}。",
        "no_space": "货舱空间不足。",
        "cargo_hold": "📦 货舱 ({used}/{total})",
        "cargo_empty": "货舱为空。",
        "cargo_line": "  {name}: {qty}",
        "sell_prompt": "出售 (输入名称): ",
        "dont_have": "你没有 {goods}。",

        # Shipyard menu (4 options)
        "shipyard_title": "⚓ 船坞 - {city}",
        "shipyard_1": "1. 🛒 购买船只",
        "shipyard_2": "2. 🔧 修理船队",
        "shipyard_3": "3. 📊 查看船队",
        "shipyard_4": "4. 🔙 返回",
        "ship_header": "编号 名称            等级  价格",
        "ship_line": "{i}.   {name:<12} {level:>5}  {cost:>6}",
        "fleet_title": "🚢 你的船队 ({count}/5)",
        "fleet_line": "{i}. {name} Lv.{level} | 耐久:{hp}/{max_hp}",
        "max_ships": "你已有5艘船 (上限)。",
        "repair_prompt": "修理 (a)全部 或 (s)选择: ",
        "repaired": "修理 {count} 艘船，花费 {cost} 金币。",
        "all_full": "所有船只耐久已满。",

        # City Hall menu (4 options)
        "cityhall_title": "🏛️  市政厅 - {city}",
        "investment_info": "你的份额: {ratio}% | 等级: {level}/4",
        "guild_info": "商会: {guilds}",
        "cityhall_1": "1. 💰 投资 ({cost} 金币)",
        "cityhall_2": "2. 📚 训练技能",
        "cityhall_3": "3. 📊 查看商会",
        "cityhall_4": "4. 🔙 返回",
        "invest_success": "投资 {amount} 金币。现为 {ratio}% (等级 {level})。",
        "train_header": "技能训练:",
        "train_line": "{i}. {name}: Lv.{current} → {next} ({cost} 金币)",
        "train_prompt": "训练 (1-3): ",
        "trained": "{skill} 升级到 {level} 级!",

        # Tavern menu (4 options)
        "tavern_title": "🍷 酒馆 - {city}",
        "rumor_level": "最高传闻等级: {level}",
        "tavern_1": "1. 💬 与NPC交谈",
        "tavern_2": "2. 🍺 喝一杯 (5金币)",
        "tavern_3": "3. 🗝️ 查看线索",
        "tavern_4": "4. 🔙 返回",
        "npc_header": "NPC:",
        "npc_line": "{i}. {name} - {desc}",
        "npc_prompt": "交谈对象 (1-{max}): ",
        "npc_says": '{name}: "{content}"',
        "collect_clue": "收集此线索? (y/n): ",
        "clue_found": "发现线索: {hint}",
        "clue_status": "🗝️ 线索: {count}/5",
        "clue_list": "{i}. {hint}",

        # Travel menu (4 options + cancel)
        "travel_title": "🗺️  从 {city} 出发",
        "dest_header": "目的地:",
        "dest_line": "{i}. {name} ({region}) - {days} 天",
        "dest_prompt": "前往 (1-{max}, 0=取消): ",
        "no_dest": "没有可选目的地。",
        "sailing": "⚓ 启航前往 {dest}...",
        "voyage_complete": "航行完成: {days} 天",
        "event_line": "🌊 {desc}",
        "effect_gold": "💰 金币: {change}",
        "effect_damage": "⚔️ 损伤: {damage}",
        "effect_rep": "⭐ 声望: {change}",
        "arrived": "📍 抵达 {city}!",

        # Regions
        "region_europe": "欧洲",
        "region_mediterranean": "地中海",
        "region_asia": "亚洲",

        # Misc
        "press_enter": "按回车继续...",
        "thanks_playing": "感谢游玩 海洋低语!",
    }
}


class I18n:
    """Internationalization manager."""

    def __init__(self, lang: str = "en"):
        self.lang = lang

    def set_language(self, lang: str) -> None:
        """Set current language."""
        if lang in STRINGS:
            self.lang = lang

    def get(self, key: str, **kwargs) -> str:
        """Get localized string with optional formatting."""
        text = STRINGS.get(self.lang, STRINGS["en"]).get(key, key)
        if kwargs:
            text = text.format(**kwargs)
        return text

    def __call__(self, key: str, **kwargs) -> str:
        """Shorthand for get()."""
        return self.get(key, **kwargs)


# Global instance
_i18n: I18n = I18n()


def get_i18n() -> I18n:
    """Get global i18n instance."""
    return _i18n


def set_language(lang: str) -> None:
    """Set global language."""
    _i18n.set_language(lang)


def t(key: str, **kwargs) -> str:
    """Get translated string."""
    return _i18n.get(key, **kwargs)
