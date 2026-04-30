"""Market system with auto-trade and distance premiums."""
from typing import Dict, List, Tuple
try:
    from ..models.player import Player
    from ..models.city import City
    from ..models.goods import DEFAULT_GOODS
except ImportError:
    from models.player import Player
    from models.city import City
    from models.goods import DEFAULT_GOODS


class MarketSystem:
    """Trading system with smart auto-trade."""

    def __init__(self):
        self.goods_catalog = DEFAULT_GOODS

    def get_available_goods(self, city: City) -> List[Tuple[int, str, int, int]]:
        """Get goods: (index, name, price, max_qty)."""
        goods_list = []
        for i, name in enumerate(city.get_available_goods(), 1):
            price = city.get_price(name)
            max_qty = city.get_goods_limit(name)
            goods_list.append((i, name, price, max_qty))
        return goods_list[:4]

    def get_cargo_with_distance_premium(self, player: Player, destination: City,
                                         origin: City) -> List[Tuple[str, int, int]]:
        """Get cargo with distance premium applied."""
        distance = origin.distance_to(destination)
        result = []
        for name, qty in player.cargo.items():
            sell_price = destination.get_sell_price(name, distance)
            result.append((name, sell_price, qty))
        return result

    def auto_trade(self, player: Player, city: City, origin_city: City = None,
                    distance_traveled: int = 0) -> Tuple[bool, str, dict]:
        """Auto-trade: Sell cargo with distance premium, then buy goods.

        Smart logic:
        - Only sell if distance_traveled > 0 (distance premium applies)
        - Otherwise just buy goods to fill cargo
        - Use 50% gold for buying
        """
        summary = {"sold": {}, "bought": {}, "gold_earned": 0, "gold_spent": 0}

        # Step 1: Sell cargo ONLY if we traveled (distance premium)
        if player.cargo and distance_traveled > 0:
            sell_results = self._auto_sell_with_premium(player, city, distance_traveled)
            summary["sold"] = sell_results["items"]
            summary["gold_earned"] = sell_results["gold"]

        # Step 2: Buy goods if cargo has space
        if player.available_cargo_space > 0 and player.gold > 10:
            buy_results = self._auto_buy_best(player, city)
            summary["bought"] = buy_results["items"]
            summary["gold_spent"] = buy_results["gold"]

        msg = self._format_auto_trade_summary(summary)
        return True, msg, summary

    def _auto_sell_with_premium(self, player: Player, city: City,
                                 distance: int) -> dict:
        """Sell all cargo with distance premium."""
        sold_items = {}
        total_gold = 0

        cargo_copy = list(player.cargo.items())
        for name, qty in cargo_copy:
            # Use base price + distance premium
            sell_price = city.get_sell_price(name, distance)
            earnings = int(sell_price * qty * (1 + player.commerce * 0.1))
            total_gold += earnings
            sold_items[name] = {"qty": qty, "price": sell_price, "earned": earnings}
            player.cargo.pop(name)

        player.gold += total_gold
        return {"items": sold_items, "gold": total_gold}

    def auto_buy_only(self, player: Player, city: City) -> Tuple[bool, str, dict]:
        """Auto-buy goods without selling (for starting city)."""
        summary = {"sold": {}, "bought": {}, "gold_earned": 0, "gold_spent": 0}

        if player.available_cargo_space > 0 and player.gold > 10:
            buy_results = self._auto_buy_best(player, city)
            summary["bought"] = buy_results["items"]
            summary["gold_spent"] = buy_results["gold"]

        msg = self._format_auto_trade_summary(summary)
        return True, msg, summary

    def _auto_sell_all(self, player: Player, city: City, origin: City = None) -> dict:
        """Sell all cargo automatically."""
        sold_items = {}
        total_gold = 0

        cargo_copy = list(player.cargo.items())
        for name, qty in cargo_copy:
            distance = origin.distance_to(city) if origin else 0
            price = city.get_sell_price(name, distance)
            earnings = int(price * qty * (1 + player.commerce * 0.1))
            total_gold += earnings
            sold_items[name] = {"qty": qty, "price": price, "earned": earnings}
            player.cargo.pop(name)

        player.gold += total_gold
        return {"items": sold_items, "gold": total_gold}

    def _auto_buy_best(self, player: Player, city: City) -> dict:
        """Buy best value goods with half gold."""
        available = self.get_available_goods(city)
        if not available:
            return {"items": {}, "gold": 0}

        budget = player.gold // 2  # Use half gold for buying
        if budget < 10:
            return {"items": {}, "gold": 0}

        bought_items = {}
        spent = 0

        # Buy best profit potential goods first
        for idx, name, price, limit in available:
            # Calculate how many we can afford and fit
            can_afford = budget // max(1, price)
            can_fit = player.available_cargo_space
            qty = min(can_afford, can_fit, limit, 20)  # Max 20 per type

            if qty > 0 and price * qty <= budget - spent:
                cost = price * qty
                player.gold -= cost
                player.add_cargo(name, qty)
                bought_items[name] = {"qty": qty, "price": price, "cost": cost}
                spent += cost

        return {"items": bought_items, "gold": spent}

    def _format_auto_trade_summary(self, summary: dict) -> str:
        """Format auto-trade result for display."""
        lines = ["📦 AUTO-TRADE COMPLETE"]

        if summary["sold"]:
            lines.append(" Sold:")
            for name, data in summary["sold"].items():
                lines.append(f"  {data['qty']} {name} @ {data['price']}g = +{data['earned']}g")
            lines.append(f" Total earned: {summary['gold_earned']}g")

        if summary["bought"]:
            lines.append(" Bought:")
            for name, data in summary["bought"].items():
                lines.append(f"  {data['qty']} {name} @ {data['price']}g = -{data['cost']}g")
            lines.append(f" Total spent: {summary['gold_spent']}g")

        return "\n".join(lines)

    def get_profit_estimate(self, player: Player, city: City, origin: City) -> List[Tuple[str, int, int]]:
        """Estimate profit if traveling to destination city."""
        distance = origin.distance_to(city)
        estimates = []
        for name, qty in player.cargo.items():
            local_price = origin.get_price(name) if origin else 0
            dest_price = city.get_sell_price(name, distance)
            profit = (dest_price - local_price) * qty
            estimates.append((name, local_price, dest_price, profit))
        return estimates

    def buy_goods_by_index(self, player: Player, city: City, index: int,
                           quantity: int) -> Tuple[bool, str]:
        """Buy goods by menu index (1-4)."""
        available = self.get_available_goods(city)
        if index < 1 or index > len(available):
            return False, f"选择 1-{len(available)}"

        idx, name, price, limit = available[index - 1]

        if quantity > limit:
            return False, f"最大可买: {limit}"

        if quantity > player.available_cargo_space:
            return False, f"货舱空间不足"

        total = price * quantity
        if not player.can_afford(total):
            return False, f"金币不足 (需要 {total})"

        player.spend_gold(total)
        player.add_cargo(name, quantity)
        return True, f"买入 {quantity} {name}，花费 {total}g"

    def sell_specific(self, player: Player, city: City, goods_name: str,
                      quantity: int, origin: City = None) -> Tuple[bool, str]:
        """Sell specific goods with distance premium."""
        if goods_name not in player.cargo:
            return False, f"没有 {goods_name}"

        if player.cargo[goods_name] < quantity:
            return False, f"数量不足"

        distance = origin.distance_to(city) if origin else 0
        price = city.get_sell_price(goods_name, distance)
        revenue = int(price * quantity * (1 + player.commerce * 0.1))

        player.remove_cargo(goods_name, quantity)
        player.gold += revenue
        return True, f"卖出 {quantity} {goods_name}，收入 {revenue}g"
