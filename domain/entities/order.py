from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
from uuid import uuid4
from decimal import Decimal

from domain.enums.order_status import OrderStatus
from domain.entities.order_line import OrderLine
from domain.value_objects.money import Money


@dataclass
class Order:
    """
    Агрегат Заказ - главная сущность системы.
    
    Агрегат - это группа связанных объектов, которые:
    1. Имеют одну корневую сущность (Order)
    2. Изменяются как единое целое
    3. Заказ и OrderLine - части одного агрегата
    """
    
    # Идентификатор заказа (генерируется автоматически)
    id: str = field(default_factory=lambda: str(uuid4()))
    
    # Строки заказа (OrderLine) - часть агрегата
    lines: List[OrderLine] = field(default_factory=list)
    
    # Статус заказа
    status: OrderStatus = OrderStatus.CREATED
    
    # Даты
    created_at: datetime = field(default_factory=datetime.now)
    paid_at: Optional[datetime] = None
    
    def __post_init__(self):
        """
        Проверяем инварианты после создания объекта.
        
        Инвариант - это бизнес-правило, которое всегда должно выполняться.
        """
        self._validate_invariants()
    
    def _validate_invariants(self) -> None:
        """Проверка всех инвариантов (бизнес-правил)"""
        # Инвариант 4: итоговая сумма = сумме строк
        calculated_total = self._calculate_total_from_lines()
        if self.total_amount != calculated_total:
            raise ValueError(
                f"Итоговая сумма не совпадает с суммой строк: "
                f"{self.total_amount} != {calculated_total}"
            )
    
    def _calculate_total_from_lines(self) -> Money:
        """Считаем сумму из всех строк заказа"""
        if not self.lines:
            return Money(Decimal("0.00"))
        
        total = Money(Decimal("0.00"))
        for line in self.lines:
            total = total + line.total
        return total
    
    @property
    def total_amount(self) -> Money:
        """
        Общая сумма заказа.
        Это computed property (вычисляемое свойство).
        """
        return self._calculate_total_from_lines()
    
    @property
    def is_empty(self) -> bool:
        """Пустой ли заказ? (нет строк)"""
        return len(self.lines) == 0
    
    @property
    def can_be_modified(self) -> bool:
        """Можно ли изменять заказ?"""
        return self.status.can_be_modified()
    
    def add_line(self, line: OrderLine) -> None:
        """
        Добавить строку в заказ.
        
        Бизнес-правило: нельзя изменять оплаченный заказ.
        """
        # Проверяем инвариант 3: после оплаты нельзя менять строки заказа
        if not self.can_be_modified:
            raise ValueError("Нельзя изменять оплаченный заказ")
        
        # Добавляем строку
        self.lines.append(line)
        
        # Проверяем все инварианты
        self._validate_invariants()
    
    def remove_line(self, product_id: str) -> None:
        """Удалить строку заказа по ID товара"""
        if not self.can_be_modified:
            raise ValueError("Нельзя изменять оплаченный заказ")
        
        # Ищем строку с таким product_id
        initial_count = len(self.lines)
        self.lines = [line for line in self.lines if line.product_id != product_id]
        
        # Если ничего не удалили - ошибка
        if len(self.lines) == initial_count:
            raise ValueError(f"Товар с ID {product_id} не найден в заказе")
        
        self._validate_invariants()
    
    def pay(self) -> None:
        """
        Оплатить заказ.
        
        Проверяем бизнес-правила:
        1. Нельзя оплатить пустой заказ
        2. Нельзя оплатить заказ повторно
        """
        # Инвариант 1: нельзя оплатить пустой заказ
        if self.is_empty:
            raise ValueError("Нельзя оплатить пустой заказ")
        
        # Инвариант 2: нельзя оплатить заказ повторно
        if self.status == OrderStatus.PAID:
            raise ValueError("Заказ уже оплачен")
        
        # Меняем статус
        self.status = OrderStatus.PAID
        self.paid_at = datetime.now()
    
    def get_line_by_product_id(self, product_id: str) -> Optional[OrderLine]:
        """Найти строку заказа по ID товара"""
        for line in self.lines:
            if line.product_id == product_id:
                return line
        return None
    
    def __str__(self) -> str:
        """Строковое представление заказа"""
        lines_str = "\n".join(f"  • {line}" for line in self.lines)
        return (
            f"Заказ #{self.id[:8]}... ({self.status.value})\n"
            f"Создан: {self.created_at.strftime('%Y-%m-%d %H:%M')}\n"
            f"Строки заказа:\n{lines_str}\n"
            f"ИТОГО: {self.total_amount}"
        )


# Пример использования
if __name__ == "__main__":
    print("=== Тестирование класса Order ===\n")
    
    # 1. Создаем пустой заказ
    order = Order()
    print("1. Создан пустой заказ:")
    print(f"   ID: {order.id}")
    print(f"   Статус: {order.status.value}")
    print(f"   Пустой: {order.is_empty}")
    print(f"   Можно изменять: {order.can_be_modified}")
    print()
    
    # 2. Добавляем товары
    print("2. Добавляем товары в заказ:")
    
    # Создаем товары
    book_price = Money(Decimal("29.99"))
    mug_price = Money(Decimal("15.50"))
    
    book_line = OrderLine(
        product_id="BOOK001",
        product_name="Python Programming",
        price=book_price,
        quantity=2
    )
    
    mug_line = OrderLine(
        product_id="MUG001",
        product_name="Coffee Mug",
        price=mug_price,
        quantity=1
    )
    
    # Добавляем в заказ
    order.add_line(book_line)
    order.add_line(mug_line)
    
    print(f"   Добавлено 2 товара")
    print(f"   Итоговая сумма: {order.total_amount}")
    print()
    
    # 3. Пытаемся оплатить
    print("3. Оплачиваем заказ:")
    try:
        order.pay()
        print(f"   Заказ оплачен!")
        print(f"   Новый статус: {order.status.value}")
        print(f"   Дата оплаты: {order.paid_at}")
        print(f"   Можно изменять: {order.can_be_modified}")
    except ValueError as e:
        print(f"   Ошибка: {e}")
    print()
    
    # 4. Пытаемся изменить оплаченный заказ
    print("4. Пытаемся добавить товар в оплаченный заказ:")
    try:
        new_line = OrderLine(
            product_id="PEN001",
            product_name="Pen",
            price=Money(Decimal("5.00")),
            quantity=3
        )
        order.add_line(new_line)
    except ValueError as e:
        print(f"   Ошибка (как и ожидалось): {e}")
    
    print("\n" + "="*50)
    print("Полная информация о заказе:")
    print(order)
