from typing import Dict, Any
from domain.interfaces.repositories import OrderRepository
from domain.interfaces.payment_gateway import PaymentGateway
from domain.entities.order import Order
from domain.enums.order_status import OrderStatus


class PayOrderUseCase:
    """
    Use Case (Сценарий использования): Оплата заказа.
    """
    
    def __init__(
        self,
        order_repository: OrderRepository,
        payment_gateway: PaymentGateway
    ):
        self.order_repository = order_repository
        self.payment_gateway = payment_gateway
    
    def execute(self, order_id: str) -> Dict[str, Any]:
        """
        Выполнить оплату заказа.
        """
        print(f"[PayOrderUseCase] Начинаем оплату заказа {order_id}")
        
        # Шаг 1: Загружаем заказ
        order = self.order_repository.get_by_id(order_id)
        if not order:
            error_msg = f"Заказ {order_id} не найден"
            print(f"[PayOrderUseCase] Ошибка: {error_msg}")
            raise ValueError(error_msg)
        
        print(f"[PayOrderUseCase] Заказ загружен: {order.id}, сумма: {order.total_amount}")
        
        # Шаг 2: Проверяем, можно ли оплатить заказ (без изменения статуса)
        try:
            if order.is_empty:
                raise ValueError("Нельзя оплатить пустой заказ")
            if order.status == OrderStatus.PAID:
                raise ValueError("Заказ уже оплачен")
        except ValueError as e:
            error_msg = f"Нельзя оплатить заказ: {e}"
            print(f"[PayOrderUseCase] Ошибка проверки: {error_msg}")
            raise ValueError(error_msg)
        
        # Шаг 3: Вызываем платежный шлюз (ПРЕЖДЕ чем менять статус!)
        print(f"[PayOrderUseCase] Вызываем платежный шлюз для суммы {order.total_amount}")
        payment_success = self.payment_gateway.charge(order_id, order.total_amount)
        
        if not payment_success:
            error_msg = f"Платежный шлюз вернул ошибку для заказа {order_id}"
            print(f"[PayOrderUseCase] Ошибка: {error_msg}")
            raise RuntimeError(error_msg)
        
        print(f"[PayOrderUseCase] Платеж успешен, ID транзакции: "
              f"{self.payment_gateway.get_last_transaction_id()}")
        
        # Шаг 4: Теперь меняем статус заказа
        order.pay()  # Статус меняется на PAID
        
        # Шаг 5: Сохраняем обновленный заказ
        self.order_repository.save(order)
        print(f"[PayOrderUseCase] Заказ сохранен с новым статусом: {order.status.value}")
        
        # Шаг 6: Возвращаем результат
        result = {
            "success": True,
            "order_id": order.id,
            "amount": float(order.total_amount.amount),
            "currency": order.total_amount.currency,
            "status": order.status.value,
            "paid_at": order.paid_at.isoformat() if order.paid_at else None,
            "transaction_id": self.payment_gateway.get_last_transaction_id()
        }
        
        print(f"[PayOrderUseCase] Оплата завершена успешно")
        return result


# Пример использования
if __name__ == "__main__":
    print("=== Тестирование PayOrderUseCase ===\n")
    
    from decimal import Decimal
    from domain.entities.order import Order
    from domain.entities.order_line import OrderLine
    from domain.value_objects.money import Money
    from domain.interfaces.repositories import SimpleOrderRepository
    from domain.interfaces.payment_gateway import SimplePaymentGateway
    
    repository = SimpleOrderRepository()
    payment_gateway = SimplePaymentGateway(success_rate=1.0)
    use_case = PayOrderUseCase(repository, payment_gateway)
    
    order = Order()
    order.add_line(OrderLine(
        product_id="ITEM001",
        product_name="Test Item",
        price=Money(Decimal("25.50")),
        quantity=3
    ))
    
    repository.save(order)
    print(f"Создан заказ: {order.id}")
    print(f"Сумма заказа: {order.total_amount}\n")
    
    try:
        result = use_case.execute(order.id)
        print("Результат оплаты:")
        for key, value in result.items():
            print(f"  {key}: {value}")
    except Exception as e:
        print(f"Ошибка при оплате: {e}")
