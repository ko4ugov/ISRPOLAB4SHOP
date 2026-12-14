from datetime import date
from decimal import Decimal

from shop import Cart, Product, PromoCode, PromoType


def main():
    pen = Product("PEN-1", "Ручка", Decimal("49.90"), stock=100)
    notebook = Product("NB-1", "Блокнот", Decimal("199.00"), stock=20)
    bag = Product("BAG-1", "Рюкзак", Decimal("3500"), stock=3)

    cart = Cart()
    cart.add(pen, 12)       # сработает оптовая скидка
    cart.add(notebook, 2)
    cart.add(bag)

    promo = PromoCode("spring10", PromoType.PERCENT, 10, min_order=1000,
                      expires=date(2030, 1, 1))
    cart.apply_promo(promo)

    print(cart.receipt())


if __name__ == "__main__":
    main()
