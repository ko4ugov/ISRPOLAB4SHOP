from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    price: Decimal
    stock: int

    def __post_init__(self):
        if not self.sku or not self.sku.strip():
            raise ValueError("Артикул не может быть пустым")
        if not self.name or not self.name.strip():
            raise ValueError("Название не может быть пустым")

        price = Decimal(str(self.price))
        if price < 0:
            raise ValueError("Цена не может быть отрицательной")
        object.__setattr__(self, "price", price)

        if not isinstance(self.stock, int) or self.stock < 0:
            raise ValueError("Остаток должен быть целым числом >= 0")
