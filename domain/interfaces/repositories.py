from abc import ABC, abstractmethod
from typing import Optional, Protocol
from domain.entities.order import Order


class OrderRepository(Protocol):
    """
    Интерфейс (протокол) для работы с хранилищем заказов.
    
    Интерфейс - это контракт, который говорит:
    "Вот какие методы должны быть у всех репозиториев заказов"
    
    Protocol в Python - это способ описать интерфейс.
    """
    
    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        """
        Найти заказ по ID.
        
        Args:
            order_id: ID заказа
            
        Returns:
            Order если найден, None если не найден
        """
        ...
    
    @abstractmethod
    def save(self, order: Order) -> None:
        """
        Сохранить заказ.
        
        Args:
            order: заказ для сохранения
        """
        ...
    
    @abstractmethod
    def exists(self, order_id: str) -> bool:
        """
        Проверить, существует ли заказ.
        
        Args:
            order_id: ID заказа
            
        Returns:
            True если заказ существует
        """
        ...


# Пример простой реализации (для понимания)
class SimpleOrderRepository(OrderRepository):
    """
    Простая реализация интерфейса OrderRepository.
    Используется только для демонстрации.
    """
    
    def __init__(self):
        self._storage = {}  # Словарь для хранения заказов
    
    def get_by_id(self, order_id: str) -> Optional[Order]:
        return self._storage.get(order_id)
    
    def save(self, order: Order) -> None:
        self._storage[order.id] = order
    
    def exists(self, order_id: str) -> bool:
        return order_id in self._storage


# Пример использования
if __name__ == "__main__":
    print("=== Тестирование интерфейса OrderRepository ===\n")
    
    # Создаем репозиторий
    repo = SimpleOrderRepository()
    
    # Создаем тестовый заказ
    from domain.entities.order import Order
    from domain.entities.order_line import OrderLine
    from domain.value_objects.money import Money
    from decimal import Decimal
    
    order = Order()
    order.add_line(OrderLine(
        product_id="TEST",
        product_name="Test Product",
        price=Money(Decimal("10.00")),
        quantity=2
    ))
    
    print("1. Сохраняем заказ в репозитории")
    repo.save(order)
    
    print(f"2. Заказ существует? {repo.exists(order.id)}")
    
    print("3. Получаем заказ по ID")
    retrieved_order = repo.get_by_id(order.id)
    
    if retrieved_order:
        print(f"   Получен заказ #{retrieved_order.id[:8]}...")
        print(f"   Сумма: {retrieved_order.total_amount}")
    else:
        print("   Заказ не найден")
