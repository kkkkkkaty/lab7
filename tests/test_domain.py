import pytest
from decimal import Decimal
from domain.value_objects.money import Money
from domain.entities.order_line import OrderLine
from domain.entities.order import Order
from domain.enums.order_status import OrderStatus


class TestMoney:
    """Тесты для Value Object Money"""
    
    def test_create_money(self):
        """Создание объекта Money"""
        money = Money(Decimal("100.50"))
        assert money.amount == Decimal("100.50")
        assert money.currency == "USD"
    
    def test_create_money_with_currency(self):
        """Создание Money с указанием валюты"""
        money = Money(Decimal("50.00"), "EUR")
        assert money.amount == Decimal("50.00")
        assert money.currency == "EUR"
    
    def test_negative_amount_raises_error(self):
        """Отрицательная сумма вызывает ошибку"""
        with pytest.raises(ValueError, match="Сумма не может быть отрицательной"):
            Money(Decimal("-10.00"))
    
    def test_addition(self):
        """Сложение денег"""
        m1 = Money(Decimal("100.00"))
        m2 = Money(Decimal("50.00"))
        result = m1 + m2
        assert result.amount == Decimal("150.00")
    
    def test_addition_different_currencies_raises_error(self):
        """Сложение разных валют вызывает ошибку"""
        m1 = Money(Decimal("100.00"), "USD")
        m2 = Money(Decimal("50.00"), "EUR")
        with pytest.raises(ValueError, match="Нельзя складывать разные валюты"):
            _ = m1 + m2
    
    def test_multiplication(self):
        """Умножение денег на количество"""
        money = Money(Decimal("10.00"))
        result = money * 3
        assert result.amount == Decimal("30.00")
    
    def test_equality(self):
        """Проверка равенства"""
        m1 = Money(Decimal("100.00"))
        m2 = Money(Decimal("100.00"))
        m3 = Money(Decimal("200.00"))
        assert m1 == m2
        assert m1 != m3


class TestOrderLine:
    """Тесты для строки заказа"""
    
    def test_create_order_line(self):
        """Создание строки заказа"""
        price = Money(Decimal("29.99"))
        line = OrderLine(
            product_id="BOOK001",
            product_name="Python Book",
            price=price,
            quantity=2
        )
        assert line.product_id == "BOOK001"
        assert line.quantity == 2
    
    def test_total_calculation(self):
        """Расчет общей стоимости строки"""
        price = Money(Decimal("10.00"))
        line = OrderLine(
            product_id="ITEM001",
            product_name="Item",
            price=price,
            quantity=3
        )
        assert line.total.amount == Decimal("30.00")
    
    def test_zero_quantity_raises_error(self):
        """Нулевое количество вызывает ошибку"""
        price = Money(Decimal("10.00"))
        with pytest.raises(ValueError, match="Количество должно быть не меньше 1"):
            OrderLine(
                product_id="ITEM001",
                product_name="Item",
                price=price,
                quantity=0
            )
    
    def test_increase_quantity(self):
        """Увеличение количества"""
        price = Money(Decimal("5.00"))
        line = OrderLine(
            product_id="ITEM001",
            product_name="Item",
            price=price,
            quantity=2
        )
        line.increase_quantity(3)
        assert line.quantity == 5
        assert line.total.amount == Decimal("25.00")


class TestOrder:
    """Тесты для заказа"""
    
    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.order = Order()
        self.price = Money(Decimal("10.00"))
    
    def test_create_empty_order(self):
        """Создание пустого заказа"""
        assert self.order.is_empty is True
        assert self.order.status == OrderStatus.CREATED
        assert self.order.total_amount.amount == Decimal("0.00")
    
    def test_add_line(self):
        """Добавление строки в заказ"""
        line = OrderLine(
            product_id="ITEM001",
            product_name="Item",
            price=self.price,
            quantity=2
        )
        self.order.add_line(line)
        
        assert not self.order.is_empty
        assert len(self.order.lines) == 1
        assert self.order.total_amount.amount == Decimal("20.00")
    
    def test_cannot_add_line_to_paid_order(self):
        """Нельзя добавить строку в оплаченный заказ"""
        # Создаем и оплачиваем заказ
        line = OrderLine(
            product_id="ITEM001",
            product_name="Item",
            price=self.price,
            quantity=1
        )
        self.order.add_line(line)
        self.order.pay()
        
        # Пытаемся добавить еще одну строку
        new_line = OrderLine(
            product_id="ITEM002",
            product_name="Item 2",
            price=self.price,
            quantity=1
        )
        
        with pytest.raises(ValueError, match="Нельзя изменять оплаченный заказ"):
            self.order.add_line(new_line)
    
    def test_cannot_pay_empty_order(self):
        """Нельзя оплатить пустой заказ"""
        with pytest.raises(ValueError, match="Нельзя оплатить пустой заказ"):
            self.order.pay()
    
    def test_cannot_pay_already_paid_order(self):
        """Нельзя оплатить заказ повторно"""
        line = OrderLine(
            product_id="ITEM001",
            product_name="Item",
            price=self.price,
            quantity=1
        )
        self.order.add_line(line)
        self.order.pay()  # первая оплата
        
        with pytest.raises(ValueError, match="Заказ уже оплачен"):
            self.order.pay()  # вторая оплата
    
    def test_total_calculation_with_multiple_lines(self):
        """Расчет суммы с несколькими строками"""
        # Добавляем несколько строк
        line1 = OrderLine(
            product_id="ITEM001",
            product_name="Item 1",
            price=Money(Decimal("10.00")),
            quantity=2
        )
        line2 = OrderLine(
            product_id="ITEM002",
            product_name="Item 2",
            price=Money(Decimal("15.00")),
            quantity=3
        )
        
        self.order.add_line(line1)
        self.order.add_line(line2)
        
        # Проверяем расчет: (10 * 2) + (15 * 3) = 20 + 45 = 65
        assert self.order.total_amount.amount == Decimal("65.00")
    
    def test_remove_line(self):
        """Удаление строки из заказа"""
        line1 = OrderLine(
            product_id="ITEM001",
            product_name="Item 1",
            price=self.price,
            quantity=1
        )
        line2 = OrderLine(
            product_id="ITEM002",
            product_name="Item 2",
            price=self.price,
            quantity=1
        )
        
        self.order.add_line(line1)
        self.order.add_line(line2)
        assert len(self.order.lines) == 2
        
        # Удаляем одну строку
        self.order.remove_line("ITEM001")
        assert len(self.order.lines) == 1
        assert self.order.lines[0].product_id == "ITEM002"
    
    def test_cannot_remove_line_from_paid_order(self):
        """Нельзя удалить строку из оплаченного заказа"""
        line = OrderLine(
            product_id="ITEM001",
            product_name="Item",
            price=self.price,
            quantity=1
        )
        self.order.add_line(line)
        self.order.pay()
        
        with pytest.raises(ValueError, match="Нельзя изменять оплаченный заказ"):
            self.order.remove_line("ITEM001")


if __name__ == "__main__":
    print("Запуск тестов домена...")
    pytest.main([__file__, "-v"])
