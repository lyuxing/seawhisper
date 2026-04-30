"""Automation strategy profiles and exit conditions."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import random


class AutoMode(Enum):
    MANUAL = "manual"
    SEMI_AUTO = "semi_auto"
    FULL_AUTO = "full_auto"


class ExitCondition(Enum):
    TREASURE = "treasure"       # 找到宝藏
    GOLD_TARGET = "gold_target" # 达到金币目标
    TURN_LIMIT = "turn_limit"   # 达到回合上限
    MANUAL = "manual"           # 手动停止


class TradeStrategy(Enum):
    AGGRESSIVE = "aggressive"   # 高风险高回报，远距离贸易
    BALANCED = "balanced"       # 平衡策略
    CONSERVATIVE = "conservative" # 保守，短距离频繁交易


class InvestStrategy(Enum):
    AGGRESSIVE = "aggressive"   # 大额投资快速解锁商品
    BALANCED = "balanced"       # 按需投资
    MINIMAL = "minimal"         # 最小投资


class FleetStrategy(Enum):
    AGGRESSIVE = "aggressive"   # 快速扩张到5艘船
    BALANCED = "balanced"       # 按需扩张
    MINIMAL = "minimal"         # 只维护现有船


class SkillStrategy(Enum):
    NAVIGATION_FIRST = "navigation_first"  # 优先航海（寻宝）
    COMMERCE_FIRST = "commerce_first"      # 优先商业（赚钱）
    BALANCED = "balanced"                   # 平衡发展


@dataclass
class AutoSettings:
    """Settings for semi-auto mode."""
    auto_trade: bool = False
    auto_sail: bool = False
    auto_upgrade: bool = False
    auto_tavern: bool = False
    auto_repair: bool = False


@dataclass
class StrategyProfile:
    """Complete strategy profile for automation."""
    name: str = "balanced"

    # 交易策略
    trade_strategy: TradeStrategy = TradeStrategy.BALANCED
    trade_ratio: float = 0.5  # 买入时使用多少比例的金币

    # 投资策略
    invest_strategy: InvestStrategy = InvestStrategy.BALANCED
    invest_threshold: int = 500  # 金币超过此值时投资

    # 船队策略
    fleet_strategy: FleetStrategy = FleetStrategy.BALANCED
    fleet_threshold: int = 1000  # 金币超过此值时买船
    max_ships: int = 5

    # 技能策略
    skill_strategy: SkillStrategy = SkillStrategy.BALANCED
    skill_threshold: int = 300  # 金币超过此值时训练

    # 退出条件
    exit_condition: ExitCondition = ExitCondition.TREASURE
    gold_target: int = 10000  # 金币目标
    turn_limit: int = 200     # 回合上限

    # 酒馆策略
    tavern_threshold: int = 20  # 声望超过此值时去酒馆
    clue_priority: bool = True  # 优先收集线索


# 预设策略
STRATEGY_PRESETS = {
    "aggressive": StrategyProfile(
        name="激进策略",
        trade_strategy=TradeStrategy.AGGRESSIVE,
        trade_ratio=0.7,
        invest_strategy=InvestStrategy.AGGRESSIVE,
        invest_threshold=1000,  # 先赚钱再投资
        fleet_strategy=FleetStrategy.AGGRESSIVE,
        fleet_threshold=2000,   # 先赚钱再买船
        skill_strategy=SkillStrategy.COMMERCE_FIRST,
        skill_threshold=800,    # 先赚钱再训练
        gold_target=50000,
        turn_limit=300
    ),
    "balanced": StrategyProfile(
        name="平衡策略",
        trade_strategy=TradeStrategy.BALANCED,
        trade_ratio=0.5,
        invest_strategy=InvestStrategy.BALANCED,
        invest_threshold=500,
        fleet_strategy=FleetStrategy.BALANCED,
        fleet_threshold=1000,
        skill_strategy=SkillStrategy.BALANCED,
        skill_threshold=300,
        gold_target=20000,
        turn_limit=200
    ),
    "treasure_hunter": StrategyProfile(
        name="寻宝策略",
        trade_strategy=TradeStrategy.BALANCED,
        trade_ratio=0.4,
        invest_strategy=InvestStrategy.MINIMAL,
        invest_threshold=2000,
        fleet_strategy=FleetStrategy.BALANCED,
        fleet_threshold=1500,
        skill_strategy=SkillStrategy.NAVIGATION_FIRST,
        skill_threshold=500,    # 航海优先但要先赚钱
        tavern_threshold=10,
        clue_priority=True,
        gold_target=10000,
        turn_limit=150
    ),
    "merchant": StrategyProfile(
        name="商人策略",
        trade_strategy=TradeStrategy.AGGRESSIVE,
        trade_ratio=0.6,
        invest_strategy=InvestStrategy.AGGRESSIVE,
        invest_threshold=800,
        fleet_strategy=FleetStrategy.AGGRESSIVE,
        fleet_threshold=1500,
        skill_strategy=SkillStrategy.COMMERCE_FIRST,
        skill_threshold=400,
        tavern_threshold=30,
        clue_priority=False,
        gold_target=100000,
        turn_limit=500
    ),
    "conservative": StrategyProfile(
        name="保守策略",
        trade_strategy=TradeStrategy.CONSERVATIVE,
        trade_ratio=0.3,
        invest_strategy=InvestStrategy.MINIMAL,
        invest_threshold=2000,
        fleet_strategy=FleetStrategy.MINIMAL,
        fleet_threshold=5000,
        skill_strategy=SkillStrategy.BALANCED,
        skill_threshold=1000,
        gold_target=5000,
        turn_limit=100
    ),
}


@dataclass
class AutoDecision:
    """Result of an auto decision."""
    action: str
    target: str
    reason: str
    priority: int


class AutomationEngine:
    """AI engine with strategy support."""

    def __init__(self, seed: Optional[int] = None, strategy: StrategyProfile = None):
        self.rng = random.Random(seed)
        self.turn_count = 0
        self.strategy = strategy or STRATEGY_PRESETS["balanced"]
        self.stats = {
            "trades": 0,
            "sails": 0,
            "invests": 0,
            "trainings": 0,
            "ship_purchases": 0,
            "tavern_visits": 0,
            "gold_history": [],
        }

    def check_exit(self, player) -> Tuple[bool, str]:
        """Check if should exit auto-run."""
        # 找到宝藏
        if player.treasure_unlocked:
            return True, "🎉 找到宝藏！游戏胜利！"

        # 达到金币目标
        if self.strategy.exit_condition == ExitCondition.GOLD_TARGET:
            if player.gold >= self.strategy.gold_target:
                return True, f"💰 达到金币目标 {self.strategy.gold_target}g！"

        # 达到回合上限
        if self.turn_count >= self.strategy.turn_limit:
            return True, f"⏰ 达到回合上限 {self.strategy.turn_limit}"

        return False, ""

    def decide_action(self, player, city, cities: Dict,
                       settings: AutoSettings = None) -> Optional[AutoDecision]:
        """Decide next action based on strategy."""
        self.turn_count += 1
        self.stats["gold_history"].append(player.gold)

        decisions = []
        strategy = self.strategy

        has_cargo = bool(player.cargo)
        cargo_ratio = player.used_cargo_space / max(1, player.total_cargo_capacity)

        # P1: 紧急修理
        for ship in player.ships:
            if ship.durability < ship.max_durability * 0.2:
                decisions.append(AutoDecision("repair", "all", "紧急修理", 1))

        # P2: 航行卖货（最重要！赚钱的主要方式）
        if has_cargo:
            dest_name = self._choose_destination_by_strategy(player, city, cities)
            if dest_name:
                decisions.append(AutoDecision("sail", dest_name,
                    f"航行卖货 ({cargo_ratio:.0%}满)", 2))

        # P3: 投资解锁更多商品
        if player.gold >= strategy.invest_threshold and city.investment_level < 4:
            if strategy.invest_strategy != InvestStrategy.MINIMAL:
                cost = 100 + city.total_investment
                if player.gold >= cost:
                    decisions.append(AutoDecision("invest", city.name,
                        f"投资Lv.{city.investment_level+1}", 3))

        # P4: 扩张船队
        if len(player.ships) < strategy.max_ships and player.gold >= strategy.fleet_threshold:
            if strategy.fleet_strategy != FleetStrategy.MINIMAL:
                decisions.append(AutoDecision("buy_ship", "upgrade", "扩张船队", 5))

        # P5: 训练技能
        if player.gold >= strategy.skill_threshold and self._get_lowest_skill(player) < 5:
            skill = self._choose_skill_by_strategy(player)
            if skill:
                cost = 100 * (getattr(player, skill) + 1)
                if player.gold >= cost:
                    decisions.append(AutoDecision("train", skill, f"训练{skill}", 6))

        # P6: 酒馆收集线索
        if player.reputation >= strategy.tavern_threshold and len(player.collected_clues) < 5:
            if strategy.clue_priority or player.reputation >= 50:
                decisions.append(AutoDecision("tavern", "clue", "收集线索", 4))

        # P7: 采购货物（最后执行，需要先有空间和金币）
        if not has_cargo and player.gold > 50:
            decisions.append(AutoDecision("trade", "buy", "采购货物", 7))

        if decisions:
            decisions.sort(key=lambda d: d.priority)
            return decisions[0]

        return None

    def _get_lowest_skill(self, player) -> int:
        """Get lowest skill level."""
        return min(player.combat, player.commerce, player.navigation)

    def _choose_destination_by_strategy(self, player, city, cities: Dict) -> Optional[str]:
        """Choose destination based on trade strategy."""
        candidates = []

        for name, dest in cities.items():
            if not dest.discovered or name == city.name:
                continue

            is_connected = name in city.connections or city.name in dest.connections
            if not is_connected:
                continue

            distance = city.distance_to(dest)

            # 计算利润
            profit_score = 0
            for goods, qty in player.cargo.items():
                sell_price = dest.get_sell_price(goods, distance)
                profit_score += sell_price * qty

            # 根据策略选择
            if self.strategy.trade_strategy == TradeStrategy.AGGRESSIVE:
                # 远距离优先
                profit_score += distance * 100
            elif self.strategy.trade_strategy == TradeStrategy.CONSERVATIVE:
                # 短距离优先
                profit_score -= distance * 50

            # 寻宝优先
            if len(player.collected_clues) >= 3 and name == "Malacca":
                profit_score += 5000

            candidates.append((dest, profit_score))

        if candidates:
            candidates.sort(key=lambda x: x[1], reverse=True)
            return candidates[0][0].name

        return None

    def _choose_skill_by_strategy(self, player) -> Optional[str]:
        """Choose skill to train based on strategy."""
        strategy = self.strategy.skill_strategy

        if strategy == SkillStrategy.NAVIGATION_FIRST:
            if player.navigation < 4:
                return "navigation"
            if player.commerce < 5:
                return "commerce"
            if player.combat < 3:
                return "combat"
        elif strategy == SkillStrategy.COMMERCE_FIRST:
            if player.commerce < 5:
                return "commerce"
            if player.navigation < 4:
                return "navigation"
            if player.combat < 3:
                return "combat"
        else:
            # Balanced
            skills = [("navigation", player.navigation),
                      ("commerce", player.commerce),
                      ("combat", player.combat)]
            skills.sort(key=lambda x: x[1])
            return skills[0][0]

        return None

    def get_progress_report(self) -> str:
        """Generate progress report."""
        if len(self.stats["gold_history"]) < 2:
            return "刚开始运行..."

        start_gold = self.stats["gold_history"][0]
        current_gold = self.stats["gold_history"][-1]
        gold_change = current_gold - start_gold

        lines = [
            f"📊 自动运行报告 (第{self.turn_count}回合)",
            f"",
            f"💰 金币: {start_gold}g → {current_gold}g ({gold_change:+d}g)",
            f"📦 交易次数: {self.stats['trades']}",
            f"🚢 航行次数: {self.stats['sails']}",
            f"🏛️ 投资次数: {self.stats['invests']}",
            f"📚 训练次数: {self.stats['trainings']}",
            f"⚓ 购船次数: {self.stats['ship_purchases']}",
            f"🍷 酒馆访问: {self.stats['tavern_visits']}",
        ]

        return "\n".join(lines)