class ShopError(Exception):
    """Базовая ошибка магазина."""


class OutOfStockError(ShopError):
    """Запрошено больше товара, чем есть на складе."""


class ItemNotFoundError(ShopError):
    """Товара нет в корзине."""


class PromoError(ShopError):
    """Промокод нельзя применить."""


class EmptyCartError(ShopError):
    """Операция невозможна для пустой корзины."""
