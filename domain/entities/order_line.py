from dataclasses import dataclass
from typing import ClassVar
from decimal import Decimal
from domain.value_objects.money import Money


@dataclass
class OrderLine:
    """
    Сущность: Строка заказа.
    
    Часть агрегата Order (не существует отдельно от заказа).
    Содержит информацию об одном товаре в заказе.
    """
    
    # Поля класса
    product_id: str        # ID товара (уникальный в системе)
    product_name: str      # Название товара
    price: Money           # Цена за одну штуку (Value Object)
    quantity: int          # Количество
    
    # Константа класса
    MIN_QUANTITY: ClassVar[int] = 1  # Минимальное количество
    
    def __post_init__(self):
        """Проверяем данные после создания объекта."""
        # Проверка 1: количество должно быть положительным
        if self.quantity < self.MIN_QUANTITY:
            raise ValueError(f"Количество должно быть не меньше {self.MIN_QUANTITY}")
        
        # Проверка 2: цена не должна быть нулевой или отрицательной
        if self.price.amount <= 0:
            raise ValueError("Цена должна быть положительной")
    
    @property
    def total(self) -> Money:
        """
        Считаем общую стоимость строки.
        Формула: цена × количество
        
        @property делает метод свойством (можно вызывать без скобок)
        Пример: line.total вместо line.total()
        """
        return self.price * self.quantity
    
    def increase_quantity(self, additional: int) -> None:
        """Увеличить количество товара в строке."""
        if additional <= 0:
            raise ValueError("Добавляемое количество должно быть положительным")
        self.quantity += additional
    
    def __str__(self) -> str:
        """Строковое представление строки заказа."""
        return f"{self.product_name} (x{self.quantity}) - {self.total}"


# Пример использования
if __name__ == "__main__":
    # Создаем строку заказа
    try:
        # Цена за один товар
        price_per_item = Money(Decimal("29.99"))
        
        # Создаем строку заказа на 2 товара
        line = OrderLine(
            product_id="BOOK123",
            product_name="Python Programming",
            price=price_per_item,
            quantity=2
        )
        
        print("Строка заказа создана:")
        print(f"  Товар: {line.product_name}")
        print(f"  Цена за штуку: {line.price}")
        print(f"  Количество: {line.quantity}")
        print(f"  Итого: {line.total}")
        
        # Увеличиваем количество
        line.increase_quantity(1)
        print(f"\nПосле увеличения на 1: {line}")
        
        # Ошибка: отрицательное количество
        bad_line = OrderLine(
            product_id="BAD",
            product_name="Bad Product",
            price=price_per_item,
            quantity=0  # ОШИБКА!
        )
        
    except ValueError as e:
        print(f"\nОшибка при создании: {e}")
