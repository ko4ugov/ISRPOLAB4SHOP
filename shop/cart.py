from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from .errors import EmptyCartError, ItemNotFoundError, OutOfStockError, PromoError
from .models import Product
from .promo import PromoCode

BULK_THRESHOLD = 10                  # от скольки штук действует оптовая скидка
BULK_DISCOUNT = Decimal("0.10")      # 10% на позицию
FREE_SHIPPING_FROM = Decimal("5000")  # бесплатная доставка от этой суммы
SHIPPING_COST = Decimal("300")


def money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@dataclass
class CartItem:
    product: Product
    quantity: int

    @property
    def line_total(self) -> Decimal:
        total = self.product.price * self.quantity
        if self.quantity >= BULK_THRESHOLD:
            total *= 1 - BULK_DISCOUNT
        return money(total)


class Cart:
    def __init__(self):
        self._items: dict[str, CartItem] = {}
        self._promo: PromoCode | None = None

    # --- работа с товарами -------------------------------------------------

    def add(self, product: Product, quantity: int = 1) -> None:
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Количество должно быть целым числом > 0")

        current = self._items[product.sku].quantity if product.sku in self._items else 0
        if current + quantity > product.stock:
            raise OutOfStockError(
                f"{product.name}: на складе {product.stock}, "
                f"запрошено {current + quantity}"
            )

        if product.sku in self._items:
            self._items[product.sku].quantity += quantity
        else:
            self._items[product.sku] = CartItem(product, quantity)

    def remove(self, sku: str) -> None:
        if sku not in self._items:
            raise ItemNotFoundError(f"Товара {sku} нет в корзине")
        del self._items[sku]

    def set_quantity(self, sku: str, quantity: int) -> None:
        if sku not in self._items:
            raise ItemNotFoundError(f"Товара {sku} нет в корзине")
        if not isinstance(quantity, int) or quantity < 0:
            raise ValueError("Количество должно быть целым числом >= 0")
        if quantity == 0:
            del self._items[sku]
            return
        item = self._items[sku]
        if quantity > item.product.stock:
            raise OutOfStockError(
                f"{item.product.name}: на складе {item.product.stock}, "
                f"запрошено {quantity}"
            )
        item.quantity = quantity

    @property
    def is_empty(self) -> bool:
        return not self._items

    @property
    def items_count(self) -> int:
        return sum(item.quantity for item in self._items.values())

    # --- промокод ----------------------------------------------------------

    def apply_promo(self, promo: PromoCode, today: date | None = None) -> None:
        today = today or date.today()
        if not promo.is_valid_on(today):
            raise PromoError(f"Промокод {promo.code} просрочен")
        if self.subtotal() < promo.min_order:
            raise PromoError(
                f"Для промокода {promo.code} нужна сумма от {promo.min_order}"
            )
        self._promo = promo

    def clear_promo(self) -> None:
        self._promo = None

    # --- суммы -------------------------------------------------------------

    def subtotal(self) -> Decimal:
        """Сумма по позициям с учётом оптовых скидок, без промокода и доставки."""
        return money(sum((i.line_total for i in self._items.values()), Decimal("0")))

    def discount(self) -> Decimal:
        if self._promo is None:
            return Decimal("0.00")
        return self._promo.discount_for(self.subtotal())

    def shipping(self) -> Decimal:
        if self.is_empty:
            return Decimal("0.00")
        if self.subtotal() - self.discount() >= FREE_SHIPPING_FROM:
            return Decimal("0.00")
        return money(SHIPPING_COST)

    def total(self) -> Decimal:
        return money(self.subtotal() - self.discount() + self.shipping())

    # --- чек ---------------------------------------------------------------

    def receipt(self) -> str:
        if self.is_empty:
            raise EmptyCartError("Корзина пуста")

        lines = []
        for item in self._items.values():
            lines.append(
                f"{item.product.name} x{item.quantity} = {item.line_total} ₽"
            )
        lines.append(f"Товары: {self.subtotal()} ₽")
        if self._promo:
            lines.append(f"Промокод {self._promo.code}: -{self.discount()} ₽")
        lines.append(f"Доставка: {self.shipping()} ₽")
        lines.append(f"ИТОГО: {self.total()} ₽")
        return "\n".join(lines)
