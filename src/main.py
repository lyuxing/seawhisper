#!/usr/bin/env python3
"""Sea Whisper - Voice-driven sailing simulation."""
import sys
import os
import random
import time
from typing import Optional, Dict

_src_dir = os.path.dirname(os.path.abspath(__file__))
if _src_dir not in sys.path:
    sys.path.insert(0, _src_dir)

try:
    from game_state import GameState
    from systems import MarketSystem, ShipyardSystem, TavernSystem, TravelSystem
    from systems.automation import (
        AutoMode, AutoSettings, AutomationEngine, StrategyProfile,
        STRATEGY_PRESETS, ExitCondition
    )
    from i18n import t, set_language
except ImportError:
    from .game_state import GameState
    from .systems import MarketSystem, ShipyardSystem, TavernSystem, TravelSystem
    from .systems.automation import (
        AutoMode, AutoSettings, AutomationEngine, StrategyProfile,
        STRATEGY_PRESETS, ExitCondition
    )
    from .i18n import t, set_language


REGIONS = {"europe": {"en": "Europe", "zh": "欧洲"},
           "mediterranean": {"en": "Mediterranean", "zh": "地中海"},
           "asia": {"en": "Asia", "zh": "亚洲"}}


def region_name(region: str, lang: str) -> str:
    return REGIONS.get(region, {}).get(lang, region)


class SeaWhisperGame:
    """Main game with automation and strategy support."""

    def __init__(self, seed: Optional[int] = None):
        self.state = GameState(seed)
        self.market = MarketSystem()
        self.shipyard = ShipyardSystem()
        self.tavern = TavernSystem(seed)
        self.travel = TravelSystem(seed)
        self.lang = "en"
        self.auto_mode = AutoMode.MANUAL
        self.auto_settings = AutoSettings()
        self.strategy = STRATEGY_PRESETS["balanced"]
        self.engine: Optional[AutomationEngine] = None

    def start(self):
        """Start the game."""
        self._clear_screen()
        print(t("title"))

        # Language
        print(t("select_language"))
        print("1. English\n2. 中文")
        self.lang = "zh" if input("> ").strip() == "2" else "en"
        set_language(self.lang)

        self._clear_screen()
        print(t("title"))

        # Load or new
        if self.state.has_save():
            print(t("load_save"))
            if input("> ").lower() == 'y':
                self.state.load()
                print(t("game_loaded"))
            else:
                self._new_game()
        else:
            self._new_game()

        # Mode selection
        self._choose_mode()
        self._game_loop()

    def _new_game(self):
        """Create new player."""
        print(t("enter_name"))
        name = input("> ").strip() or ("船长" if self.lang == "zh" else "Captain")
        self.state.create_player(name)
        print(t("welcome", name=name))
        print(t("intro"))
        print(t("goal"))
        input("\n" + t("press_enter"))

    def _choose_mode(self):
        """Select automation mode."""
        self._clear_screen()
        print("\n" + "=" * 50)
        print("🎮 游戏模式 / Game Mode")
        print("=" * 50)

        print("\n1. 🤖 全自动托管 / Full Auto")
        print("2. 🔧 半自动托管 / Semi-Auto")
        print("3. ✋ 手动模式 / Manual")
        print("4. 📖 说明 / Help")

        choice = input("\n> ").strip()

        if choice == '1':
            self.auto_mode = AutoMode.FULL_AUTO
            self._choose_strategy()
            self._choose_exit_condition()
        elif choice == '2':
            self.auto_mode = AutoMode.SEMI_AUTO
            self._choose_strategy()
            self._configure_semi_auto()
        elif choice == '3':
            self.auto_mode = AutoMode.MANUAL
            print("\n✅ 手动模式")
        elif choice == '4':
            self._show_help()
            self._choose_mode()

    def _choose_strategy(self):
        """Select strategy profile."""
        self._clear_screen()
        print("\n" + "=" * 50)
        print("📊 选择策略 / Select Strategy")
        print("=" * 50)

        print("\n1. ⚡ 激进策略 - 快速扩张、高风险")
        print("2. ⚖️  平衡策略 - 均衡发展")
        print("3. 🗺️  寻宝策略 - 优先航海和线索")
        print("4. 💰 商人策略 - 最大化利润")
        print("5. 🛡️ 保守策略 - 稳健发展")

        choice = input("\n> ").strip()
        strategy_map = {
            '1': "aggressive",
            '2': "balanced",
            '3': "treasure_hunter",
            '4': "merchant",
            '5': "conservative"
        }
        self.strategy = STRATEGY_PRESETS.get(strategy_map.get(choice, '2'), STRATEGY_PRESETS["balanced"])
        self.engine = AutomationEngine(strategy=self.strategy)

        print(f"\n✅ 已选择: {self.strategy.name}")

    def _choose_exit_condition(self):
        """Select when to stop auto-run."""
        self._clear_screen()
        print("\n" + "=" * 50)
        print("🚪 退出条件 / Exit Condition")
        print("=" * 50)

        print("\n1. 🏆 找到宝藏时退出")
        print("2. 💰 达到金币目标 (默认10000)")
        print("3. ⏰ 达到回合上限 (默认200)")
        print("4. 🔄 以上任一条件")

        choice = input("\n> ").strip()

        if choice == '1':
            self.strategy.exit_condition = ExitCondition.TREASURE
        elif choice == '2':
            self.strategy.exit_condition = ExitCondition.GOLD_TARGET
            target = input("金币目标 / Gold target: ").strip()
            self.strategy.gold_target = int(target) if target.isdigit() else 10000
        elif choice == '3':
            self.strategy.exit_condition = ExitCondition.TURN_LIMIT
            limit = input("回合上限 / Turn limit: ").strip()
            self.strategy.turn_limit = int(limit) if limit.isdigit() else 200
        else:
            self.strategy.exit_condition = ExitCondition.TREASURE

        print(f"\n✅ 退出条件已设置")
        input(t("press_enter"))

    def _configure_semi_auto(self):
        """Configure semi-auto settings."""
        self._clear_screen()
        print("\n" + "=" * 50)
        print("🔧 半自动配置 / Semi-Auto Config")
        print("=" * 50)

        print("\n输入数字切换开关:")
        print(f"1. 自动交易: {'✅' if self.auto_settings.auto_trade else '❌'}")
        print(f"2. 自动航行: {'✅' if self.auto_settings.auto_sail else '❌'}")
        print(f"3. 自动升级: {'✅' if self.auto_settings.auto_upgrade else '❌'}")
        print(f"4. 自动酒馆: {'✅' if self.auto_settings.auto_tavern else '❌'}")
        print(f"5. 自动修理: {'✅' if self.auto_settings.auto_repair else '❌'}")
        print("0. 确认")

        while True:
            choice = input("\n> ").strip()
            if choice == '0':
                break
            elif choice == '1':
                self.auto_settings.auto_trade = not self.auto_settings.auto_trade
            elif choice == '2':
                self.auto_settings.auto_sail = not self.auto_settings.auto_sail
            elif choice == '3':
                self.auto_settings.auto_upgrade = not self.auto_settings.auto_upgrade
            elif choice == '4':
                self.auto_settings.auto_tavern = not self.auto_settings.auto_tavern
            elif choice == '5':
                self.auto_settings.auto_repair = not self.auto_settings.auto_repair

            print(f"\n当前: 交易{'✅' if self.auto_settings.auto_trade else '❌'} "
                  f"航行{'✅' if self.auto_settings.auto_sail else '❌'} "
                  f"升级{'✅' if self.auto_settings.auto_upgrade else '❌'}")

    def _show_help(self):
        """Show mode descriptions."""
        print("\n" + "=" * 50)
        print("📖 模式说明")
        print("=" * 50)
        print("""
🤖 全自动: AI自动运行直到退出条件
   - 自动交易、航行、投资、买船、训练
   - 根据策略调整行为
   - 找到宝藏或达到目标时停止

🔧 半自动: 选择自动化项目
   - 可以只自动化部分操作
   - 其余手动控制

✋ 手动: 完全手动控制
   - 所有决策自己做出
""")
        input(t("press_enter"))

    def _game_loop(self):
        """Main game loop."""
        while True:
            player = self.state.player

            if player.treasure_unlocked:
                self._clear_screen()
                print(t("victory"))
                self._show_status()
                print(f"\n🎉 恭喜！在第{player.days_elapsed}天找到宝藏！")
                print(f"💰 最终金币: {player.gold}g")
                if self.engine:
                    print(f"\n{self.engine.get_progress_report()}")
                break

            if self.auto_mode == AutoMode.FULL_AUTO:
                should_exit, reason = self._run_auto_turn()
                if should_exit:
                    print(f"\n{reason}")
                    self._show_status()
                    if self.engine:
                        print(f"\n{self.engine.get_progress_report()}")
                    break
            elif self.auto_mode == AutoMode.SEMI_AUTO:
                self._run_semi_auto_turn()
            else:
                self._city_menu()

    def _run_auto_turn(self) -> tuple:
        """Run one fully automated turn. Returns (should_exit, reason)."""
        player = self.state.player
        city = self.state.get_current_city()

        # 检查退出条件
        if self.engine:
            should_exit, reason = self.engine.check_exit(player)
            if should_exit:
                return True, reason

        # 显示进度
        self._clear_screen()
        print(f"\n🤖 全自动模式 - 第{self.engine.turn_count if self.engine else 0}回合")
        print("=" * 50)
        self._show_status()

        # 执行自动决策
        decision = self.engine.decide_action(player, city, self.state.cities)
        if decision:
            success, msg = self._execute_auto_decision(decision)
            print(f"\n{msg}")
        else:
            print("\n⏸️ 等待中...")

        # 每10回合显示进度报告
        if self.engine and self.engine.turn_count % 10 == 0:
            print(f"\n{self.engine.get_progress_report()}")

        # 暂停或继续
        print("\n按回车继续 (或输入 's' 停止)...")
        inp = input()
        if inp.lower() == 's':
            return True, "⏹️ 用户停止"

        return False, ""

    def _run_semi_auto_turn(self):
        """Run semi-auto turn."""
        player = self.state.player
        city = self.state.get_current_city()

        # 自动部分
        if self.engine:
            decision = self.engine.decide_action(player, city, self.state.cities, self.auto_settings)
            if decision:
                # 只执行已启用的自动操作
                auto_actions = {
                    "trade": self.auto_settings.auto_trade,
                    "sail": self.auto_settings.auto_sail,
                    "repair": self.auto_settings.auto_repair,
                    "tavern": self.auto_settings.auto_tavern,
                    "train": self.auto_settings.auto_upgrade,
                    "buy_ship": self.auto_settings.auto_upgrade,
                    "invest": self.auto_settings.auto_upgrade,
                }

                if auto_actions.get(decision.action, False):
                    success, msg = self._execute_auto_decision(decision)
                    print(f"\n[自动] {msg}")
                    input(t("press_enter"))
                    return

        # 手动部分
        self._city_menu()

    def _execute_auto_decision(self, decision) -> tuple:
        """Execute an automated decision."""
        player = self.state.player
        city = self.state.get_current_city()
        action = decision.action

        self.engine.stats[f"{action}s"] = self.engine.stats.get(f"{action}s", 0) + 1

        if action == "trade":
            success, msg, _ = self.market.auto_buy_only(player, city)
            return success, f"采购: {msg}"

        elif action == "sail":
            dest = self.state.cities.get(decision.target)
            if dest and dest.discovered:
                distance = city.distance_to(dest)
                # 卖货
                if player.cargo:
                    self.market.auto_trade(player, dest, city, distance)
                # 航行
                self.travel.travel(player, dest, city)
                city = dest
                # 买货
                dest.player_invest(100)
                if player.gold > 10:
                    self.market.auto_buy_only(player, dest)
                return True, f"航行至 {dest.name}"

        elif action == "invest":
            cost = 100 + city.total_investment
            if player.gold >= cost:
                player.gold -= cost
                city.player_invest(cost)
                return True, f"投资 {cost}g, Lv.{city.investment_level}"
            return False, "金币不足"

        elif action == "buy_ship":
            ships = self.shipyard.get_available_ships()
            for name, level, cargo, cost in ships:
                if player.gold >= cost and len(player.ships) < 5:
                    player.gold -= cost
                    from models.ship import Ship
                    player.ships.append(Ship(name=name, level=level))
                    return True, f"购买 {name}"
            return False, "无法购船"

        elif action == "train":
            skill = decision.target
            cost = 100 * (getattr(player, skill) + 1)
            if player.gold >= cost:
                player.gold -= cost
                current = getattr(player, skill)
                setattr(player, skill, current + 1)
                return True, f"{skill} → Lv.{current + 1}"
            return False, "金币不足"

        elif action == "tavern":
            player.reputation += 1
            return True, "酒馆: 声望+1"

        elif action == "repair":
            success, msg, cost = self.shipyard.repair_all_ships(player)
            return success, f"修理: {msg}"

        return False, "未知操作"

    def _clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def _show_status(self):
        p = self.state.player
        print(f"\n💰 {p.gold}g | 📅 {p.days_elapsed}d | ⭐ {p.reputation} | 📦 {p.used_cargo_space}/{p.total_cargo_capacity}")
        print(f"⚔️{p.combat} 💼{p.commerce} 🧭{p.navigation}" + (f" | 🗝️{len(p.collected_clues)}/5" if p.collected_clues else ""))

    # ================= CITY MENU (Manual Mode) =================
    def _city_menu(self):
        """Main city menu."""
        self._clear_screen()
        city = self.state.get_current_city()
        mode_str = {"manual": "手动", "semi_auto": "半自动", "full_auto": "全自动"}.get(self.auto_mode.value, "")

        print(f"\n📍 {city.name} ({region_name(city.region, self.lang)}) [{mode_str}]")
        print("=" * 40)
        self._show_status()

        print(f"\n1. 🏪 市场")
        print("2. 🍷 酒馆")
        print("3. 🗺️  航行")
        print("4. 📊 更多")

        choice = input("\n> ").strip()
        if choice == '1':
            self._trade_menu()
        elif choice == '2':
            self._tavern_menu()
        elif choice == '3':
            self._travel_menu()
        elif choice == '4':
            self._more_menu()

    def _trade_menu(self):
        """Trading menu."""
        city = self.state.get_current_city()
        player = self.state.player

        self._clear_screen()
        print(t("market_title", city=city.name))
        print("=" * 40)
        self._show_status()

        if player.cargo:
            print("\n📦 当前货物:")
            for name, qty in player.cargo.items():
                print(f"  {name}: {qty}")

        city.player_invest(100)
        goods = self.market.get_available_goods(city)
        print(f"\n🏪 可购买 (Lv.{city.investment_level}):")
        for i, name, price, limit in goods:
            print(f"  {i}. {name}: {price}g (限{limit})")

        print(f"\n1. 🔄 一键交易")
        print("2. 📋 手动购买")
        print("3. 💰 手动卖出")
        print("4. 🔙 返回")

        choice = input("\n> ").strip()
        if choice == '1':
            self._auto_trade()
        elif choice == '2':
            self._manual_buy(goods)
        elif choice == '3':
            self._manual_sell()
        elif choice == '4':
            return

    def _auto_trade(self):
        """Auto-trade."""
        city = self.state.get_current_city()
        player = self.state.player
        success, msg, summary = self.market.auto_trade(player, city, None, 0)
        print(f"\n{msg}")
        input("\n" + t("press_enter"))

    def _manual_buy(self, goods):
        """Manual buy."""
        if not goods:
            print("无商品")
            input(t("press_enter"))
            return
        print(f"\n选择商品 (1-{len(goods)}):")
        idx = input("> ").strip()
        if not idx.isdigit():
            return
        idx = int(idx)
        if idx < 1 or idx > len(goods):
            return
        i, name, price, limit = goods[idx - 1]
        max_buy = min(limit, self.state.player.available_cargo_space)
        print(f"购买 {name} (最多{max_buy}):")
        qty = input("> ").strip()
        if not qty.isdigit():
            return
        success, msg = self.market.buy_goods_by_index(
            self.state.player, self.state.get_current_city(), idx, int(qty))
        print(msg)
        input(t("press_enter"))

    def _manual_sell(self):
        """Manual sell."""
        player = self.state.player
        if not player.cargo:
            print("货舱为空")
            input(t("press_enter"))
            return
        print("\n选择卖出:")
        cargo_list = list(player.cargo.items())
        for i, (name, qty) in enumerate(cargo_list, 1):
            print(f"  {i}. {name}: {qty}")
        idx = input("\n> ").strip()
        if not idx.isdigit():
            return
        idx = int(idx) - 1
        if idx < 0 or idx >= len(cargo_list):
            return
        name, max_qty = cargo_list[idx]
        print(f"数量 (最多{max_qty}):")
        qty = input("> ").strip()
        if not qty.isdigit():
            return
        success, msg = self.market.sell_specific(player, self.state.get_current_city(), name, int(qty))
        print(msg)
        input(t("press_enter"))

    def _tavern_menu(self):
        """Tavern for rumors."""
        city = self.state.get_current_city()
        player = self.state.player

        self._clear_screen()
        print(t("tavern_title", city=city.name))
        print("=" * 40)
        self._show_status()

        print(f"\n声望: {player.reputation} | 最高传闻等级: {player.max_rumor_level}")
        if player.collected_clues:
            print(f"🗝️ 已收集: {len(player.collected_clues)}/5")

        print(f"\n1. 💬 打听传闻")
        print("2. 🍺 喝一杯 (5g, +1声望)")
        print("3. 🗝️ 查看线索")
        print("4. 🔙 返回")

        choice = input("\n> ").strip()
        if choice == '1':
            self._hear_rumors()
        elif choice == '2':
            if player.gold >= 5:
                player.gold -= 5
                player.reputation += 1
                print("声望+1")
            else:
                print("金币不足")
            input(t("press_enter"))
        elif choice == '3':
            self._view_clues()
        elif choice == '4':
            return

    def _hear_rumors(self):
        """Hear rumors."""
        city = self.state.get_current_city()
        player = self.state.player
        npcs = self.tavern.get_available_npcs(city, player)

        print("\n可以交谈:")
        for i, npc in enumerate(npcs, 1):
            print(f"  {i}. {npc['name']}")

        idx = input("\n> ").strip()
        if not idx.isdigit():
            return
        idx = int(idx) - 1
        if idx < 0 or idx >= len(npcs):
            return

        npc = npcs[idx]
        success, content, rumor = self.tavern.get_rumors_from_npc(player, npc, city)
        print(f"\n💬 {npc['name']}: \"{content}\"")

        if rumor and rumor.clue_fragment:
            print("\n🎁 重要线索!")
            if input("收集? (y/n): ").lower() == 'y':
                success, msg = self.tavern.collect_clue_from_rumor(player, rumor)
                print(msg)
                player.reputation += 2
        input(t("press_enter"))

    def _view_clues(self):
        """View clues."""
        player = self.state.player
        if not player.collected_clues:
            print("\n暂无线索")
        else:
            print(f"\n🗝️ 线索 ({len(player.collected_clues)}/5):")
            from models.treasure import FRAGMENTS
            for i, cid in enumerate(player.collected_clues, 1):
                frag = FRAGMENTS.get(cid)
                if frag:
                    print(f"  {i}. {frag.hint_text}")

        can_find, msg = self.state.can_find_treasure()
        print(f"\n🏆 {msg}")

        if can_find and player.current_city == "Malacca":
            if input("\n寻找宝藏? (y/n): ").lower() == 'y':
                success, reward, msg = self.state.find_treasure()
                print(msg)
        input(t("press_enter"))

    def _travel_menu(self):
        """Travel menu."""
        city = self.state.get_current_city()
        player = self.state.player
        connected = self.state.get_connected_cities()

        for cname, c in self.state.cities.items():
            if not c.discovered and self.state.can_discover_city(cname):
                c.discovered = True
                print(f"\n🗺️ 发现: {cname}!")

        destinations = [c for c in connected if c.discovered][:4]
        if not destinations:
            print("\n暂无目的地")
            input(t("press_enter"))
            return

        self._clear_screen()
        print(t("travel_title", city=city.name))
        print("=" * 40)
        self._show_status()

        if player.cargo:
            print("\n📦 预估收益:")
            for dest in destinations[:3]:
                profit = sum(dest.get_sell_price(n, city.distance_to(dest)) * q for n, q in player.cargo.items())
                print(f"  {dest.name}: ~{profit}g")

        print(f"\n目的地:")
        for i, dest in enumerate(destinations, 1):
            days = self.travel.calculate_travel_days(player, dest, city)
            print(f"  {i}. {dest.name} ({region_name(dest.region, self.lang)}) - {days}天")
        print("  0. 取消")

        choice = input("\n> ").strip()
        if choice == '0' or not choice.isdigit():
            return
        idx = int(choice) - 1
        if idx < 0 or idx >= len(destinations):
            return
        self._do_travel(destinations[idx])

    def _do_travel(self, destination):
        """Execute travel."""
        city = self.state.get_current_city()
        player = self.state.player

        distance = city.distance_to(destination)
        if player.cargo:
            self.market.auto_trade(player, destination, city, distance)

        print(f"\n⚓ 启航前往 {destination.name}...")
        result = self.travel.travel(player, destination, city)

        print(f"\n{'=' * 50}")
        print(f"航行完成: {result['days']}天")
        print("=" * 50)

        for event in result.get("events", []):
            status = "✅" if event['success'] else "❌"
            print(f"\n🌊 {event['description']} {status}")
            effects = event.get('effects', {})
            if effects.get('gold', 0) != 0:
                print(f"   💰 金币: {effects['gold']:+d}")
            if effects.get('durability', 0) < 0:
                print(f"   ⚔️ 损伤: {-effects['durability']}")
            if effects.get('reputation', 0) != 0:
                print(f"   ⭐ 声望: {effects['reputation']:+d}")

        print(f"\n📍 抵达 {destination.name}!")
        input(t("press_enter"))

    def _more_menu(self):
        """More options."""
        self._clear_screen()
        print(t("more_menu_title"))
        print("=" * 40)
        self._show_status()

        print(f"\n1. ⚓ 船坞")
        print("2. 🏛️  市政厅")
        print("3. 📊 状态")
        print("4. 💾 存档退出")

        choice = input("\n> ").strip()
        if choice == '1':
            self._shipyard_menu()
        elif choice == '2':
            self._invest_menu()
        elif choice == '3':
            self._status_detail()
            input(t("press_enter"))
        elif choice == '4':
            self._save_game()

    def _shipyard_menu(self):
        """Ship management."""
        player = self.state.player

        self._clear_screen()
        print(t("shipyard_title", city=self.state.get_current_city().name))
        print("=" * 40)
        self._show_status()

        print(f"\n🚢 船队 ({len(player.ships)}/5):")
        for i, s in enumerate(player.ships, 1):
            hp = f"{s.durability}/{s.max_durability}"
            status = "⚠️" if s.durability < s.max_durability else "✅"
            print(f"  {i}. {s.name} Lv.{s.level} | HP:{hp} {status}")

        print(f"\n1. 🛒 购买船只")
        print("2. 🔧 修理")
        print("3. ⬆️ 升级")
        print("4. 🔙 返回")

        choice = input("\n> ").strip()
        if choice == '1':
            self._buy_ship()
        elif choice == '2':
            success, msg, cost = self.shipyard.repair_all_ships(player)
            print(msg)
            input(t("press_enter"))
        elif choice == '3':
            self._upgrade_ship()
        elif choice == '4':
            return

    def _buy_ship(self):
        """Buy ship."""
        player = self.state.player
        if len(player.ships) >= 5:
            print("已达上限")
            input(t("press_enter"))
            return

        ships = self.shipyard.get_available_ships()
        print("\n可购买:")
        for i, name, level, cargo, cost in ships:
            print(f"  {i}. {name} Lv.{level} - {cost}g")

        choice = input("\n> ").strip()
        if not choice.isdigit():
            return
        idx = int(choice) - 1
        if idx < 0 or idx >= len(ships):
            return

        _, name, level, _, cost = ships[idx]
        if player.gold < cost:
            print(f"金币不足 (需要{cost}g)")
        else:
            player.gold -= cost
            from models.ship import Ship
            player.ships.append(Ship(name=name, level=level))
            print(f"购买 {name}")
        input(t("press_enter"))

    def _upgrade_ship(self):
        """Upgrade ship."""
        player = self.state.player
        if not player.ships:
            print("无船只")
            return

        print("\n选择船只:")
        for i, s in enumerate(player.ships, 1):
            if s.can_upgrade:
                print(f"  {i}. {s.name} Lv.{s.level}→{s.level+1} ({s.upgrade_cost}g)")

        choice = input("\n> ").strip()
        if not choice.isdigit():
            return
        idx = int(choice) - 1
        if idx < 0 or idx >= len(player.ships):
            return

        ship = player.ships[idx]
        if not ship.can_upgrade:
            print("已达最高")
        elif player.gold < ship.upgrade_cost:
            print("金币不足")
        else:
            player.gold -= ship.upgrade_cost
            ship.upgrade()
            print(f"{ship.name} 升级到 Lv.{ship.level}")
        input(t("press_enter"))

    def _invest_menu(self):
        """City investment."""
        city = self.state.get_current_city()
        player = self.state.player

        self._clear_screen()
        print(t("cityhall_title", city=city.name))
        print("=" * 40)
        self._show_status()

        info = self.market.get_investment_info(city)
        print(f"\n📊 投资: Lv.{info['level']}/4 ({info['ratio']}% 份额)")

        cost = self.market.calculate_investment_cost(city)
        print(f"\n1. 💰 投资 ({cost}g)")
        print("2. 📚 训练")
        print("3. 📊 商会")
        print("4. 🔙 返回")

        choice = input("\n> ").strip()
        if choice == '1':
            if player.gold >= cost:
                player.gold -= cost
                city.player_invest(cost)
                info = self.market.get_investment_info(city)
                print(f"投资成功! Lv.{info['level']}")
            else:
                print(f"金币不足 (需要{cost}g)")
            input(t("press_enter"))
        elif choice == '2':
            self._train_skill()
        elif choice == '3':
            guilds = self.state.get_region_guilds(city.region)
            print("\n商会竞争:")
            for g in guilds:
                invested = g.investments.get(city.name, 0)
                print(f"  • {g.name}: {g.wealth}g | 投资: {invested}g")
            input(t("press_enter"))
        elif choice == '4':
            return

    def _train_skill(self):
        """Train skill."""
        player = self.state.player
        skills = ["combat", "commerce", "navigation"]

        print("\n训练技能:")
        for i, name in enumerate(skills, 1):
            level = getattr(player, name)
            if level < 10:
                cost = 100 * (level + 1)
                print(f"  {i}. {name} Lv.{level}→{level+1} ({cost}g)")

        choice = input("\n> ").strip()
        if not choice.isdigit():
            return
        idx = int(choice) - 1
        if idx < 0 or idx >= 3:
            return

        name = skills[idx]
        level = getattr(player, name)
        if level >= 10:
            print("已达最高")
            return

        cost = 100 * (level + 1)
        if player.gold < cost:
            print("金币不足")
            return

        player.gold -= cost
        setattr(player, name, level + 1)
        print(f"{name} 升级到 Lv.{level + 1}")
        input(t("press_enter"))

    def _status_detail(self):
        """Detailed status."""
        player = self.state.player
        city = self.state.get_current_city()

        print(f"\n👤 {player.name}")
        print(f"📅 第 {player.days_elapsed} 天")
        print(f"📍 {city.name} ({region_name(city.region, self.lang)})")
        print(f"\n⚔️ 战斗: {player.combat}")
        print(f"💼 商业: {player.commerce}")
        print(f"🧭 航海: {player.navigation}")
        print(f"⭐ 声望: {player.reputation}")

        if player.collected_clues:
            print(f"\n🗝️ 线索: {len(player.collected_clues)}/5")

        can_find, msg = self.state.can_find_treasure()
        print(f"\n🏆 {msg}")

    def _save_game(self):
        """Save and exit."""
        if self.state.save():
            print(t("save_success"))
        else:
            print(t("save_failed"))
        print(t("goodbye"))
        sys.exit(0)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Sea Whisper")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--auto", action="store_true", help="Start in full auto mode")
    parser.add_argument("--strategy", type=str, choices=["aggressive", "balanced", "treasure_hunter", "merchant", "conservative"], default="balanced")
    args = parser.parse_args()

    game = SeaWhisperGame(seed=args.seed)
    if args.auto:
        game.auto_mode = AutoMode.FULL_AUTO
        game.strategy = STRATEGY_PRESETS.get(args.strategy, STRATEGY_PRESETS["balanced"])
        game.state.create_player("Auto Captain")
    game.start()


if __name__ == "__main__":
    main()
