import pytest
from decimal import Decimal
from application.use_cases.pay_order_use_case import PayOrderUseCase
from infrastructure.repositories.in_memory_order_repository import InMemoryOrderRepository
from infrastructure.payment.fake_payment_gateway import FakePaymentGateway
from domain.entities.order import Order
from domain.entities.order_line import OrderLine
from domain.value_objects.money import Money


class TestIntegration:
    """Интеграционные тесты всей системы"""
    
    def test_full_payment_flow(self):
        """Полный поток оплаты заказа через все слои"""
        # 1. Инициализируем все компоненты
        repository = InMemoryOrderRepository()
        payment_gateway = FakePaymentGateway(success_rate=1.0)
        use_case = PayOrderUseCase(repository, payment_gateway)
        
        # 2. Создаем заказ (Domain слой)
        order = Order()
        order.add_line(OrderLine(
            product_id="LAPTOP001",
            product_name="Laptop",
            price=Money(Decimal("999.99")),
            quantity=1
        ))
        order.add_line(OrderLine(
            product_id="MOUSE001",
            product_name="Mouse",
            price=Money(Decimal("49.99")),
            quantity=2
        ))
        
        # 3. Сохраняем заказ (Infrastructure слой)
        repository.save(order)
        assert repository.exists(order.id) is True
        
        # 4. Оплачиваем заказ (Application слой + все остальные)
        result = use_case.execute(order.id)
        
        # 5. Проверяем результат
        assert result["success"] is True
        assert result["status"] == "paid"
        
        # 6. Проверяем состояние системы
        #    - Заказ в репозитории обновлен
        updated_order = repository.get_by_id(order.id)
        assert updated_order.status.value == "paid"
        
        #    - Платежный шлюз вызван
        assert len(payment_gateway.transactions) == 1
        transaction = payment_gateway.transactions[0]
        assert transaction["order_id"] == order.id
        assert transaction["success"] is True
        
        #    - Сумма правильная
        expected_total = Decimal("999.99") + (Decimal("49.99") * 2)
        assert transaction["amount"].amount == expected_total
    
    def test_payment_flow_with_gateway_failure(self):
        """Поток оплаты с ошибкой платежного шлюза"""
        # Создаем шлюз, который всегда падает
        repository = InMemoryOrderRepository()
        payment_gateway = FakePaymentGateway(success_rate=0.0)
        use_case = PayOrderUseCase(repository, payment_gateway)
        
        # Создаем и сохраняем заказ
        order = Order()
        order.add_line(OrderLine(
            product_id="TEST",
            product_name="Test",
            price=Money(Decimal("100.00")),
            quantity=1
        ))
        repository.save(order)
        
        # Пытаемся оплатить
        with pytest.raises(RuntimeError, match="Платежный шлюз вернул ошибку"):
            use_case.execute(order.id)
        
        # Проверяем, что заказ НЕ оплачен
        updated_order = repository.get_by_id(order.id)
        assert updated_order.status.value == "created"  # не изменился
        
        # Платежный шлюз был вызван, но транзакция неуспешна
        assert len(payment_gateway.transactions) == 1
        assert payment_gateway.transactions[0]["success"] is False


if __name__ == "__main__":
    print("Запуск интеграционных тестов...")
    pytest.main([__file__, "-v"])
