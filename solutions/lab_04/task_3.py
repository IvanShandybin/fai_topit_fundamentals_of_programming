from collections import deque
from collections.abc import Iterable, Iterator
from itertools import islice
from typing import TypeVar
import tracemalloc

T = TypeVar("T")


def read_measurements(lines: Iterable[str]) -> Iterator[float]:
    """Преобразует непустые строки в числа."""
    for line in lines:
        if line.strip():
            yield float(line)


def filter_range(values: Iterable[float], minimum: float, maximum: float) -> Iterator[float]:
    """Пропускает числа из закрытого интервала."""
    for value in values:
        if minimum <= value <= maximum:
            yield value


def moving_average(values: Iterable[float], window_size: int) -> Iterator[float]:
    """Выдаёт среднее для каждого полного окна."""
    if not isinstance(window_size, int) or window_size <= 0:
        raise ValueError("Размер окна должен быть положительным целым числом")
    window = deque()
    total = 0.0
    for value in values:
        if len(window) == window_size:
            total -= window.popleft()
        window.append(value)
        total += value
        if len(window) == window_size:
            yield total / window_size


def take(n: int, iterable: Iterable[T]) -> Iterator[T]:
    """Выдаёт до n первых элементов."""
    yield from islice(iterable, n)


def drop(n: int, iterable: Iterable[T]) -> Iterator[T]:
    """Пропускает n элементов и выдаёт остаток."""
    yield from islice(iterable, n, None)


def batch(iterable: Iterable[T], size: int) -> Iterator[tuple[T, ...]]:
    """Группирует элементы, сохраняя последний неполный пакет."""
    if size <= 0:
        raise ValueError("Размер пакета должен быть положительным")
    iterator = iter(iterable)
    while group := tuple(islice(iterator, size)):
        yield group


if __name__ == "__main__":
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]

    # Обход по частям, повторное создание и группировка результатов.
    stream = moving_average(filter_range(read_measurements(raw_lines), 0, 20), 2)
    print("Первые два:", next(stream), next(stream))
    print("Остаток:", list(stream), "Повтор:", list(stream))
    stream = moving_average(filter_range(read_measurements(raw_lines), 0, 20), 2)
    print("Новый конвейер:", list(stream))
    print("Исходные строки:", raw_lines)
    stream = moving_average(filter_range(read_measurements(raw_lines), 0, 20), 2)
    print("Пакеты:", list(batch(take(3, drop(1, stream)), 2)))

    # Включения и генераторное выражение.
    print([x * x for x in range(1, 21) if x % 2 == 0])
    print({len(line) for line in raw_lines if line})
    print({x: x * x for x in range(1, 11)})
    print(sum(x * x for x in range(100_000)))

    # Два опыта с одинаковыми данными и отдельным измерением пика.
    for mode in ("Генераторы", "Списки"):
        lines = (str(i % 21) for i in range(100_000))
        tracemalloc.start()
        if mode == "Генераторы":
            checksum = sum(moving_average(filter_range(read_measurements(lines), 0, 20), 2))
        else:
            numbers = list(read_measurements(lines))
            filtered = list(filter_range(numbers, 0, 20))
            checksum = sum(list(moving_average(filtered, 2)))
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        print(mode, "сумма:", checksum, "пик, байт:", peak)
