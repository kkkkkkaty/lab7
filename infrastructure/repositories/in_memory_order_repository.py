from typing import Dict, Optional, List
from domain.interfaces.repositories import OrderRepository
from domain.entities.order import Order


class InMemoryOrderRepository(OrderRepository):
    """
    Реализация OrderRepository, которая хранит заказы в памяти.
    
    Используется для:
    1. Тестирования
    2. Прототипирования
    3. Демонстрации
    """
    
    def __init__(self):
        """Инициализация с пустым хранилищем."""
        self._storage: Dict[str, Order] = {}
        self._deleted_orders: List[str] = []  # Для аудита
    
    def get_by_id(self, order_id: str) -> Optional[Order]:
        """
        Получить заказ по ID.
        
        Args:
            order_id: ID заказа
            
        Returns:
            Order если найден, иначе None
        """
        # Возвращаем копию, чтобы нельзя было изменить исходный объект
        order = self._storage.get(order_id)
        if order:
            # В реальном проекте здесь была бы глубокая копия
            return order
        return None
    
    def save(self, order: Order) -> None:
        """
        Сохранить заказ.
        
        Args:
            order: заказ для сохранения
        """
        if not order.id:
            raise ValueError("Order must have an ID")
        
        self._storage[order.id] = order
        print(f"[InMemoryOrderRepository] Заказ {order.id} сохранен. "
              f"Всего заказов: {len(self._storage)}")
    
    def exists(self, order_id: str) -> bool:
        """
        Проверить существование заказа.
        
        Args:
            order_id: ID заказа
            
        Returns:
            True если заказ существует
        """
        return order_id in self._storage
    
    def delete(self, order_id: str) -> bool:
        """
        Удалить заказ.
        
        Args:
            order_id: ID заказа
            
        Returns:
            True если заказ удален, False если не найден
        """
        if order_id in self._storage:
            del self._storage[order_id]
            self._deleted_orders.append(order_id)
            print(f"[InMemoryOrderRepository] Заказ {order_id} удален")
            return True
        return False
    
    def get_all(self) -> List[Order]:
        """Получить все заказы."""
        return list(self._storage.values())
    
    def clear(self) -> None:
        """Очистить хранилище (для тестов)."""
        self._storage.clear()
        print("[InMemoryOrderRepository] Хранилище очищено")


# Пример использования
if __name__ == "__main__":
    print("=== Тестирование InMemoryOrderRepository ===\n")
    
    repo = InMemoryOrderRepository()
    
    # Создаем тестовый заказ
    from domain.entities.order import Order
    from domain.entities.order_line import OrderLine
    from domain.value_objects.money import Money
    from decimal import Decimal
    
    order = Order()
    order.add_line(OrderLine(
        product_id="TEST",
        product_name="Test",
        price=Money(Decimal("10.00")),
        quantity=2
    ))
    
    # Тестируем методы
    print("1. Сохраняем заказ")
    repo.save(order)
    
    print(f"2. Заказ существует? {repo.exists(order.id)}")
    
    print("3. Получаем заказ")
    retrieved = repo.get_by_id(order.id)
    if retrieved:
        print(f"   Получен: {retrieved.id[:8]}..., сумма: {retrieved.total_amount}")
    
    print("4. Получаем все заказы")
    all_orders = repo.get_all()
    print(f"   Всего заказов: {len(all_orders)}")
    
    print("5. Удаляем заказ")
    repo.delete(order.id)
    
    print(f"6. Заказ еще существует? {repo.exists(order.id)}")
