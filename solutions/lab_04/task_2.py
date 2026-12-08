from operator import index


class StepRangeIterator:
    """Хранит позицию одного обхода целочисленного диапазона."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        self.current = index(start)
        self.stop = index(stop)
        self.step = index(step)
        if self.step == 0:
            raise ValueError("Шаг должен быть ненулевым")

    def __iter__(self) -> "StepRangeIterator":
        """Продолжает текущий обход."""
        return self

    def __next__(self) -> int:
        """Возвращает текущее число и сдвигает позицию."""
        if self.step > 0 and self.current >= self.stop:
            raise StopIteration
        if self.step < 0 and self.current <= self.stop:
            raise StopIteration
        value = self.current
        self.current += self.step
        return value


class StepRange:
    """Целочисленный диапазон с исключённой правой границей."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        self.start = index(start)
        self.stop = index(stop)
        self.step = index(step)
        if self.step == 0:
            raise ValueError("Шаг должен быть ненулевым")

    def __iter__(self) -> StepRangeIterator:
        """Начинает независимый обход."""
        return StepRangeIterator(self.start, self.stop, self.step)

    def __len__(self) -> int:
        """Вычисляет число элементов по расстоянию между границами."""
        distance = self.stop - self.start if self.step > 0 else self.start - self.stop
        stride = abs(self.step)
        return (max(0, distance) + stride - 1) // stride

    def __contains__(self, value: object) -> bool:
        """Проверяет границы и делимость смещения на шаг."""
        if not isinstance(value, int):
            return False
        if self.step > 0:
            inside = self.start <= value < self.stop
        else:
            inside = self.stop < value <= self.start
        return inside and (value - self.start) % self.step == 0

    def __repr__(self) -> str:
        """Показывает параметры конструктора."""
        return f"StepRange({self.start}, {self.stop}, {self.step})"


if __name__ == "__main__":
    for params in [(0, 5, 1), (5, 0, -1), (0, 0, 1), (0, 5, -1), (2, 11, 3)]:
        numbers = StepRange(*params)
        print(numbers, list(numbers), len(numbers))
    try:
        StepRange(0, 5, 0)
    except ValueError as error:
        print(error)

    a, b = iter(numbers), iter(numbers)
    for name, iterator in [("A", a), ("B", b), ("A", a), ("B", b)]:
        print(name, next(iterator), "Следующие позиции:", a.current, b.current)
    print("Повторный обход:", list(numbers), list(numbers))

    large = StepRange(0, 200_000, 2)
    target = 199_998
    print("Арифметическая проверка:", target in large)
    for comparisons, value in enumerate(large, 1):
        if value == target:
            print("Сравнений при обходе:", comparisons)
            break
