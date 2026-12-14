from datetime import date
from decimal import Decimal

from shop import Cart, Product, PromoCode, PromoType
from shop.errors import ShopError

CATALOG = {
    p.sku: p
    for p in [
        Product("PEN-1", "Ручка", Decimal("49.90"), stock=100),
        Product("NB-1", "Блокнот", Decimal("199.00"), stock=20),
        Product("BAG-1", "Рюкзак", Decimal("3500"), stock=3),
        Product("LAP-1", "Ноутбук", Decimal("59990"), stock=2),
    ]
}

PROMOS = {
    p.code: p
    for p in [
        PromoCode("SPRING10", PromoType.PERCENT, 10, min_order=1000),
        PromoCode("MINUS500", PromoType.FIXED, 500, min_order=2000),
        PromoCode("OLD2020", PromoType.PERCENT, 50, expires=date(2020, 12, 31)),
    ]
}

HELP = """Команды:
  catalog              — список товаров
  add SKU [кол-во]     — добавить в корзину (по умолчанию 1)
  set SKU кол-во       — изменить количество (0 = удалить)
  remove SKU           — удалить позицию
  promo КОД            — применить промокод (SPRING10, MINUS500, OLD2020)
  clear-promo          — снять промокод
  cart                 — показать чек
  help                 — эта справка
  quit                 — выход"""


def parse_qty(text: str) -> int:
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"'{text}' — не целое число")


def get_product(sku: str) -> Product:
    sku = sku.upper()
    if sku not in CATALOG:
        raise ValueError(f"Нет такого товара: {sku}. Смотрите команду catalog")
    return CATALOG[sku]


def handle(cart: Cart, line: str) -> bool:
    """Выполняет команду. Возвращает False, если нужно выйти."""
    parts = line.split()
    if not parts:
        return True
    cmd, args = parts[0].lower(), parts[1:]

    if cmd in ("quit", "exit"):
        return False
    elif cmd == "help":
        print(HELP)
    elif cmd == "catalog":
        for p in CATALOG.values():
            print(f"  {p.sku:<6} {p.name:<8} {p.price} ₽  (на складе: {p.stock})")
    elif cmd == "add" and args:
        qty = parse_qty(args[1]) if len(args) > 1 else 1
        cart.add(get_product(args[0]), qty)
        print("Добавлено.")
    elif cmd == "set" and len(args) == 2:
        cart.set_quantity(args[0].upper(), parse_qty(args[1]))
        print("Количество изменено.")
    elif cmd == "remove" and args:
        cart.remove(args[0].upper())
        print("Удалено.")
    elif cmd == "promo" and args:
        code = args[0].upper()
        if code not in PROMOS:
            raise ValueError(f"Нет такого промокода: {code}")
        cart.apply_promo(PROMOS[code])
        print("Промокод применён.")
    elif cmd == "clear-promo":
        cart.clear_promo()
        print("Промокод снят.")
    elif cmd == "cart":
        print(cart.receipt())
    else:
        print("Непонятная команда. Введите help")
    return True


def main():
    cart = Cart()
    print("Магазин. Введите help для списка команд.")
    while True:
        try:
            line = input("> ")
        except EOFError:
            break
        try:
            if not handle(cart, line):
                break
        except (ShopError, ValueError) as e:
            print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()
