from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional


@dataclass
class UIWidget:
    widget_id: str
    widget_type: str  # "button", "label", "slider", "bar", "panel"
    text: str = ""
    x: float = 0.0
    y: float = 0.0
    width: float = 120.0
    height: float = 40.0
    visible: bool = True
    enabled: bool = True
    value: float = 0.0
    min_value: float = 0.0
    max_value: float = 1.0
    on_click: Optional[Callable[[], None]] = field(default=None, repr=False, compare=False)

    def contains_point(self, px: float, py: float) -> bool:
        if not self.visible:
            return False
        return (self.x <= px <= self.x + self.width) and (self.y <= py <= self.y + self.height)

    def click(self) -> bool:
        if self.visible and self.enabled and self.on_click is not None:
            self.on_click()
            return True
        return False

    def set_normalized(self, v: float) -> float:
        clamped = max(self.min_value, min(self.max_value, v))
        self.value = clamped
        return self.value


class UIPanel:
    def __init__(self, name: str, active: bool = True) -> None:
        self.name = name
        self.active = active
        self.widgets: Dict[str, UIWidget] = {}

    def add(self, widget: UIWidget) -> UIWidget:
        self.widgets[widget.widget_id] = widget
        return widget

    def tap(self, px: float, py: float) -> Optional[str]:
        if not self.active:
            return None
        for wid, w in self.widgets.items():
            if w.contains_point(px, py) and w.click():
                return wid
        return None


@dataclass
class InventoryItem:
    item_id: str
    name: str
    max_stack: int = 99
    value: int = 10
    category: str = "general"


@dataclass
class InventorySlot:
    item: Optional[InventoryItem] = None
    quantity: int = 0

    def is_empty(self) -> bool:
        return self.item is None or self.quantity <= 0


class Inventory:
    def __init__(self, slot_count: int = 16) -> None:
        self.slots: List[InventorySlot] = [InventorySlot() for _ in range(max(1, slot_count))]

    def add_item(self, item: InventoryItem, amount: int = 1) -> int:
        """Returns leftover quantity that could not fit."""
        remaining = max(0, amount)
        if remaining == 0:
            return 0

        # Stack onto matching existing slots first
        for slot in self.slots:
            if slot.item and slot.item.item_id == item.item_id and slot.quantity < slot.item.max_stack:
                space = slot.item.max_stack - slot.quantity
                moved = min(space, remaining)
                slot.quantity += moved
                remaining -= moved
                if remaining == 0:
                    return 0

        # Place into empty slots
        for slot in self.slots:
            if slot.is_empty():
                moved = min(item.max_stack, remaining)
                slot.item = item
                slot.quantity = moved
                remaining -= moved
                if remaining == 0:
                    return 0

        return remaining

    def remove_item(self, item_id: str, amount: int = 1) -> bool:
        needed = max(0, amount)
        total = self.count_item(item_id)
        if total < needed:
            return False

        for slot in self.slots:
            if slot.item and slot.item.item_id == item_id:
                take = min(slot.quantity, needed)
                slot.quantity -= take
                needed -= take
                if slot.quantity <= 0:
                    slot.item = None
                    slot.quantity = 0
                if needed == 0:
                    break
        return True

    def count_item(self, item_id: str) -> int:
        return sum(
            s.quantity for s in self.slots if s.item is not None and s.item.item_id == item_id
        )


@dataclass
class ShopOffer:
    item: InventoryItem
    price: int
    stock: int = -1  # -1 = unlimited


class WalletAndShop:
    def __init__(self, starting_coins: int = 0) -> None:
        self.coins: int = max(0, starting_coins)
        self.offers: Dict[str, ShopOffer] = {}

    def earn(self, amount: int) -> int:
        if amount > 0:
            self.coins += amount
        return self.coins

    def spend(self, amount: int) -> bool:
        if amount < 0 or self.coins < amount:
            return False
        self.coins -= amount
        return True

    def add_offer(self, offer: ShopOffer) -> None:
        self.offers[offer.item.item_id] = offer

    def buy(self, item_id: str, inventory: Inventory, qty: int = 1) -> Dict[str, Any]:
        if qty <= 0:
            return {"ok": False, "reason": "invalid_qty"}
        offer = self.offers.get(item_id)
        if offer is None:
            return {"ok": False, "reason": "not_found"}
        if offer.stock != -1 and offer.stock < qty:
            return {"ok": False, "reason": "out_of_stock"}

        total_cost = offer.price * qty
        if self.coins < total_cost:
            return {"ok": False, "reason": "insufficient_funds"}

        leftover = inventory.add_item(offer.item, qty)
        accepted_qty = qty - leftover
        if accepted_qty <= 0:
            return {"ok": False, "reason": "inventory_full"}

        actual_cost = offer.price * accepted_qty
        self.coins -= actual_cost
        if offer.stock != -1:
            offer.stock -= accepted_qty

        return {
            "ok": True,
            "bought": accepted_qty,
            "leftover": leftover,
            "spent": actual_cost,
            "balance": self.coins,
        }
