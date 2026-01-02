from abc import ABC, abstractmethod
from typing import Protocol
from domain.value_objects.money import Money


class PaymentGateway(Protocol):
    """
    Интерфейс платежного шлюза.
    
    Платежный шлюз - это внешняя система (например, Stripe, PayPal),
    которая обрабатывает платежи.
    """
    
    @abstractmethod
    def charge(self, order_id: str, amount: Money) -> bool:
        """
        Выполнить списание средств.
        
        Args:
            order_id: ID заказа
            amount: сумма для списания
            
        Returns:
            True если платеж успешен, False если нет
        """
        ...
    
    @abstractmethod
    def get_last_transaction_id(self) -> Optional[str]:
        """
        Получить ID последней транзакции.
        
        Returns:
            ID транзакции или None если транзакций не было
        """
        ...


# Пример простой реализации
class SimplePaymentGateway(PaymentGateway):
    """
    Простая реализация PaymentGateway для тестов.
    """
    
    def __init__(self, success_rate: float = 1.0):
        """
        Args:
            success_rate: вероятность успешного платежа (0.0 - 1.0)
        """
        self.success_rate = success_rate
        self.last_transaction_id = None
        self.transactions = []  # История транзакций
    
    def charge(self, order_id: str, amount: Money) -> bool:
        """Имитация платежа"""
        import random
        
        # Генерируем ID транзакции
        transaction_id = f"TXN_{random.randint(100000, 999999)}"
        
        # Имитируем успешный/неуспешный платеж
        success = random.random() < self.success_rate
        
        # Сохраняем информацию
        transaction = {
            "id": transaction_id,
            "order_id": order_id,
            "amount": amount,
            "success": success,
            "timestamp": "2024-01-02T12:00:00"  # в реальности datetime.now()
        }
        
        self.transactions.append(transaction)
        self.last_transaction_id = transaction_id
        
        return success
    
    def get_last_transaction_id(self) -> Optional[str]:
        return self.last_transaction_id


# Пример использования
if __name__ == "__main__":
    print("=== Тестирование PaymentGateway ===\n")
    
    # Создаем платежный шлюз с 100% успехом
    gateway = SimplePaymentGateway(success_rate=1.0)
    
    # Тестовые данные
    from domain.value_objects.money import Money
    from decimal import Decimal
    
    order_id = "ORDER123"
    amount = Money(Decimal("150.75"))
    
    print(f"1. Пытаемся списать {amount} для заказа {order_id}")
    result = gateway.charge(order_id, amount)
    
    if result:
        print("   Платеж успешен!")
        print(f"   ID транзакции: {gateway.get_last_transaction_id()}")
    else:
        print("   Платеж не прошел")
