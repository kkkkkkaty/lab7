import pytest
from decimal import Decimal
from domain.entities.order import Order
from domain.entities.order_line import OrderLine
from domain.value_objects.money import Money
from application.use_cases.pay_order_use_case import PayOrderUseCase
from infrastructure.repositories.in_memory_order_repository import InMemoryOrderRepository
from infrastructure.payment.fake_payment_gateway import FakePaymentGateway


class TestPayOrderUseCase:
    """Тесты для Use Case оплаты заказа"""
    
    def setup_method(self):
        """Настройка перед каждым тестом"""
        # Создаем зависимости
        self.repository = InMemoryOrderRepository()
        self.payment_gateway = FakePaymentGateway(success_rate=1.0)
        
        # Создаем Use Case
        self.use_case = PayOrderUseCase(
            order_repository=self.repository,
            payment_gateway=self.payment_gateway
        )
        
        # Создаем тестовый заказ
        self.order = self._create_test_order()
        self.repository.save(self.order)
    
    def _create_test_order(self) -> Order:
        """Создать тестовый заказ"""
        order = Order()
        order.add_line(OrderLine(
            product_id="BOOK001",
            product_name="Python Programming",
            price=Money(Decimal("29.99")),
            quantity=2
        ))
        return order
    
    def test_successful_payment(self):
        """Успешная оплата заказа"""
        # Выполняем Use Case
        result = self.use_case.execute(self.order.id)
        
        # Проверяем результат
        assert result["success"] is True
        assert result["order_id"] == self.order.id
        assert result["amount"] == 59.98  # 29.99 * 2
        assert result["status"] == "paid"
        assert result["transaction_id"] is not None
        
        # Проверяем, что заказ обновился в репозитории
        updated_order = self.repository.get_by_id(self.order.id)
        assert updated_order.status.value == "paid"
        assert updated_order.paid_at is not None
        
        # Проверяем, что был вызван платежный шлюз
        assert len(self.payment_gateway.transactions) == 1
        transaction = self.payment_gateway.transactions[0]
        assert transaction["order_id"] == self.order.id
        assert transaction["success"] is True
    
    def test_payment_with_non_existent_order(self):
        """Оплата несуществующего заказа"""
        with pytest.raises(ValueError, match="не найден"):
            self.use_case.execute("NON_EXISTENT_ORDER_ID")
    
    def test_payment_with_empty_order(self):
        """Оплата пустого заказа"""
        # Создаем и сохраняем пустой заказ
        empty_order = Order()
        self.repository.save(empty_order)
        
        # Пытаемся оплатить
        with pytest.raises(ValueError, match="Нельзя оплатить пустой заказ"):
            self.use_case.execute(empty_order.id)
    
    def test_payment_with_already_paid_order(self):
        """Повторная оплата уже оплаченного заказа"""
        # Сначала оплачиваем заказ
        self.order.pay()
        self.repository.save(self.order)
        
        # Пытаемся оплатить еще раз
        with pytest.raises(ValueError, match="Заказ уже оплачен"):
            self.use_case.execute(self.order.id)
    
    def test_payment_gateway_failure(self):
        """Платежный шлюз возвращает ошибку"""
        # Создаем шлюз, который всегда возвращает ошибку
        failing_gateway = FakePaymentGateway(success_rate=0.0)
        use_case = PayOrderUseCase(self.repository, failing_gateway)
        
        with pytest.raises(RuntimeError, match="Платежный шлюз вернул ошибку"):
            use_case.execute(self.order.id)
    
    def test_order_cannot_be_modified_after_payment(self):
        """Заказ нельзя изменить после оплаты"""
        # Оплачиваем заказ
        self.use_case.execute(self.order.id)
        
        # Пытаемся добавить строку
        updated_order = self.repository.get_by_id(self.order.id)
        new_line = OrderLine(
            product_id="BOOK002",
            product_name="Another Book",
            price=Money(Decimal("19.99")),
            quantity=1
        )
        
        with pytest.raises(ValueError, match="Нельзя изменять оплаченный заказ"):
            updated_order.add_line(new_line)
    
    def test_total_amount_calculation_is_correct(self):
        """Правильный расчет суммы заказа"""
        # Создаем заказ с несколькими товарами
        complex_order = Order()
        complex_order.add_line(OrderLine(
            product_id="ITEM1",
            product_name="Item 1",
            price=Money(Decimal("10.00")),
            quantity=3  # 30.00
        ))
        complex_order.add_line(OrderLine(
            product_id="ITEM2",
            product_name="Item 2",
            price=Money(Decimal("15.50")),
            quantity=2  # 31.00
        ))
        # Итого: 61.00
        
        self.repository.save(complex_order)
        
        # Оплачиваем
        result = self.use_case.execute(complex_order.id)
        
        # Проверяем сумму
        assert result["amount"] == 61.00  # 30.00 + 31.00


if __name__ == "__main__":
    print("Запуск тестов Use Cases...")
    pytest.main([__file__, "-v"])
