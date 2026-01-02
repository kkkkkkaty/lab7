from typing import Optional, Dict, List
import random
from datetime import datetime
from domain.interfaces.payment_gateway import PaymentGateway
from domain.value_objects.money import Money


class FakePaymentGateway(PaymentGateway):
    """
    Фейковый платежный шлюз для тестирования.
    
    Не делает реальных платежей, только имитирует их.
    Полезен для:
    1. Модульного тестирования
    2. Разработки без доступа к реальному шлюзу
    3. Демонстрации
    """
    
    def __init__(self, success_rate: float = 1.0, simulate_delay: bool = False):
        """
        Инициализация фейкового шлюза.
        
        Args:
            success_rate: вероятность успешного платежа (0.0 - 1.0)
            simulate_delay: имитировать задержку сети
        """
        if not 0 <= success_rate <= 1:
            raise ValueError("success_rate должен быть между 0 и 1")
        
        self.success_rate = success_rate
        self.simulate_delay = simulate_delay
        self.transactions: List[Dict] = []
        self._next_transaction_id = 1000
    
    def _generate_transaction_id(self) -> str:
        """Сгенерировать ID транзакции."""
        tid = f"TXN{self._next_transaction_id:06d}"
        self._next_transaction_id += 1
        return tid
    
    def _simulate_network_delay(self) -> None:
        """Имитировать задержку сети."""
        if self.simulate_delay:
            import time
            # Случайная задержка от 0.1 до 0.5 секунд
            delay = random.uniform(0.1, 0.5)
            time.sleep(delay)
    
    def charge(self, order_id: str, amount: Money) -> bool:
        """
        Имитировать списание средств.
        
        Args:
            order_id: ID заказа
            amount: сумма
            
        Returns:
            True если "платеж" успешен
        """
        # Имитируем задержку сети
        self._simulate_network_delay()
        
        # Генерируем ID транзакции
        transaction_id = self._generate_transaction_id()
        
        # Определяем успешность платежа
        is_successful = random.random() < self.success_rate
        
        # Записываем транзакцию
        transaction = {
            "id": transaction_id,
            "order_id": order_id,
            "amount": amount,
            "success": is_successful,
            "timestamp": datetime.now().isoformat(),
            "status": "success" if is_successful else "failed"
        }
        
        self.transactions.append(transaction)
        
        # Логируем
        status = "УСПЕХ" if is_successful else "ОШИБКА"
        print(f"[FakePaymentGateway] Транзакция {transaction_id}: "
              f"{amount} для заказа {order_id} - {status}")
        
        return is_successful
    
    def get_last_transaction_id(self) -> Optional[str]:
        """Получить ID последней транзакции."""
        if not self.transactions:
            return None
        return self.transactions[-1]["id"]
    
    def get_transaction_history(self) -> List[Dict]:
        """Получить историю всех транзакций."""
        return self.transactions.copy()
    
    def get_successful_transactions(self) -> List[Dict]:
        """Получить только успешные транзакции."""
        return [t for t in self.transactions if t["success"]]
    
    def get_failed_transactions(self) -> List[Dict]:
        """Получить только неуспешные транзакции."""
        return [t for t in self.transactions if not t["success"]]
    
    def clear_history(self) -> None:
        """Очистить историю транзакций (для тестов)."""
        self.transactions.clear()
        print("[FakePaymentGateway] История транзакций очищена")


# Пример использования
if __name__ == "__main__":
    print("=== Тестирование FakePaymentGateway ===\n")
    
    # Создаем шлюз с 80% успеха
    gateway = FakePaymentGateway(success_rate=0.8)
    
    # Тестовые платежи
    from domain.value_objects.money import Money
    from decimal import Decimal
    
    test_payments = [
        ("ORDER001", Money(Decimal("100.00"))),
        ("ORDER002", Money(Decimal("50.00"))),
        ("ORDER003", Money(Decimal("200.00"))),
    ]
    
    print("Выполняем тестовые платежи:")
    for order_id, amount in test_payments:
        success = gateway.charge(order_id, amount)
        status = "✓ Успех" if success else "✗ Ошибка"
        print(f"  {order_id}: {amount} - {status}")
    
    print(f"\nВсего транзакций: {len(gateway.transactions)}")
    print(f"Успешных: {len(gateway.get_successful_transactions())}")
    print(f"Неуспешных: {len(gateway.get_failed_transactions())}")
    print(f"Последняя транзакция ID: {gateway.get_last_transaction_id()}")
