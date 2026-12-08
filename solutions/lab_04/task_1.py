def consume(iterable) -> list:
    """Собирает элементы ручными вызовами next()."""
    iterator = iter(iterable)
    result = []
    while True:
        try:
            item = next(iterator)
        except StopIteration:
            return result
        result.append(item)


def my_enumerate(iterable, start=0):
    for item in iterable:
        yield start, item
        start += 1


def my_zip(first, second):
    right = iter(second)
    for left_item in first:
        try:
            right_item = next(right)
        except StopIteration:
            return
        yield left_item, right_item


if __name__ == "__main__":
    if __package__:
        from .task_2 import StepRange
    else:
        from task_2 import StepRange

    values = [10, 20, 30]
    iterator = iter(values)
    print(iterator is values, iter(iterator) is iterator)
    print(next(iterator), next(iterator), next(iterator))
    # next(iterator)  # Четвёртый вызов возбуждает StopIteration.
    partial = iter(values)
    next(partial)
    for source in (values, (1, 2), "abc", range(3), partial):
        print(consume(source))
    iterator = iter(values)
    print("Список:", consume(values), consume(values))
    print("Итератор:", consume(iterator), consume(iterator))

    for operation in ("Нумерация", "Пары"):
        print(operation)
        sources = [values, "abc", (x * x for x in range(4)), StepRange(2, 11, 3)]
        for source in sources:
            if operation == "Нумерация":
                print(list(my_enumerate(source, 1)))
            else:
                print(list(my_zip(source, "XY")))
    print(list(my_zip("A", values)))
