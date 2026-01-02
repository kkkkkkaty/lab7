from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)  # frozen=True делает объект неизменяемым
class Money:
    """
    Value Object для представления денег.
    
    Value Object - это объект, который:
    1. Не имеет идентификатора
    2. Определяется своими значениями (amount и currency)
    3. Неизменяемый (immutable)
    4. Имеет бизнес-логику (операции с деньгами)
    """
    
    # Поля класса
    amount: Decimal       # сумма (используем Decimal для точности)
    currency: str = "USD" # валюта (по умолчанию USD)
    
    def __post_init__(self):
        """
        Выполняется после создания объекта.
        Здесь проверяем, что данные корректны.
        """
        # Проверка 1: сумма не может быть отрицательной
        if self.amount < 0:
            raise ValueError("Сумма не может быть отрицательной")
        
        # Проверка 2: если amount не Decimal, преобразуем
        if not isinstance(self.amount, Decimal):
            # object.__setattr__ потому что объект frozen (неизменяемый)
            object.__setattr__(self, 'amount', Decimal(str(self.amount)))
    
    def __add__(self, other: 'Money') -> 'Money':
        """
        Сложение денег.
        Пример: Money(100) + Money(50) = Money(150)
        """
        # Проверяем, что валюты одинаковые
        if self.currency != other.currency:
            raise ValueError(f"Нельзя складывать разные валюты: {self.currency} и {other.currency}")
        
        # Создаем новый объект Money с суммой
        return Money(self.amount + other.amount, self.currency)
    
    def __mul__(self, quantity: int) -> 'Money':
        """
        Умножение денег на количество.
        Пример: Money(10) * 3 = Money(30)
        """
        if quantity <= 0:
            raise ValueError("Количество должно быть положительным")
        
        return Money(self.amount * quantity, self.currency)
    
    def __eq__(self, other: object) -> bool:
        """
        Проверка равенства.
        Два Money равны, если равны amount и currency.
        """
        if not isinstance(other, Money):
            return False
        return self.amount == other.amount and self.currency == other.currency
    
    def __repr__(self) -> str:
        """
        Как объект будет выглядеть при печати.
        Пример: Money(100.00 USD)
        """
        return f"Money({self.amount} {self.currency})"


# Пример использования 
if __name__ == "__main__":
    # Создаем объекты Money
    m1 = Money(Decimal("100.50"))
    m2 = Money(Decimal("50.25"))
    
    # Сложение
    m3 = m1 + m2
    print(f"{m1} + {m2} = {m3}")  # Money(100.50 USD) + Money(50.25 USD) = Money(150.75 USD)
    
    # Умножение
    m4 = m1 * 3
    print(f"{m1} * 3 = {m4}")     # Money(100.50 USD) * 3 = Money(301.50 USD)
    
    # Проверка равенства
    m5 = Money(Decimal("100.50"))
    print(f"{m1} == {m5}: {m1 == m5}")  # True
    
    # Ошибка: отрицательная сумма
    try:
        bad_money = Money(Decimal("-10"))
    except ValueError as e:
        print(f"Ошибка: {e}")  # Сумма не может быть отрицательной