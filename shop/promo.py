from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from enum import Enum


class PromoType(Enum):
    PERCENT = "percent"
    FIXED = "fixed"


@dataclass(frozen=True)
class PromoCode:
    code: str
    kind: PromoType
    value: Decimal
    min_order: Decimal = Decimal("0")
    expires: date | None = None  # последний день действия включительно

    def __post_init__(self):
        object.__setattr__(self, "code", self.code.strip().upper())
        object.__setattr__(self, "value", Decimal(str(self.value)))
        object.__setattr__(self, "min_order", Decimal(str(self.min_order)))

        if not self.code:
            raise ValueError("Код не может быть пустым")
        if self.kind is PromoType.PERCENT and not (0 < self.value <= 100):
            raise ValueError("Процент должен быть в диапазоне (0, 100]")
        if self.kind is PromoType.FIXED and self.value <= 0:
            raise ValueError("Фиксированная скидка должна быть > 0")
        if self.min_order < 0:
            raise ValueError("Минимальная сумма не может быть отрицательной")

    def is_valid_on(self, day: date) -> bool:
        return self.expires is None or day <= self.expires

    def discount_for(self, amount: Decimal) -> Decimal:
        """Размер скидки для суммы заказа. Никогда не больше самой суммы."""
        if amount < self.min_order:
            return Decimal("0.00")
        if self.kind is PromoType.PERCENT:
            result = amount * self.value / 100
        else:
            result = min(self.value, amount)
        return result.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
