from enum import Enum


class OrderStatus(str, Enum):
    """
    Перечисление статусов заказа.
    
    Enum (перечисление) - это набор именованных констант.
    Используем str, Enum чтобы значения были строками.
    """
    
    # Значения перечисления
    CREATED = "created"       # Заказ создан, но не оплачен
    PAID = "paid"            # Заказ оплачен
    CANCELLED = "cancelled"  # Заказ отменён
    REFUNDED = "refunded"    # Деньги возвращены
    
    # Метод для проверки, можно ли изменять заказ
    def can_be_modified(self) -> bool:
        """Можно ли изменять заказ в этом статусе?"""
        return self == OrderStatus.CREATED


# Пример использования
if __name__ == "__main__":
    print("Все статусы заказа:")
    for status in OrderStatus:
        print(f"  - {status.name}: {status.value}")
    
    # Проверка
    status = OrderStatus.CREATED
    print(f"\nСтатус {status.value} можно изменять: {status.can_be_modified()}")
    
    status = OrderStatus.PAID
    print(f"Статус {status.value} можно изменять: {status.can_be_modified()}")
