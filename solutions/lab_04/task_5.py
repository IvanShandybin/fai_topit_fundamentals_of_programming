from abc import ABC, abstractmethod
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import TypeVar

if __package__:
    from .task_4 import Course, Student, Submission
else:
    from task_4 import Course, Student, Submission


@dataclass(frozen=True)
class CourseEvent(ABC):
    """Общий интерфейс события курса с отметкой времени в UTC."""

    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc), init=False)

    @property
    @abstractmethod
    def student_id(self) -> str:
        """Возвращает идентификатор участника."""

    @abstractmethod
    def describe(self) -> str:
        """Описывает событие для временной шкалы."""


@dataclass(frozen=True)
class SubmissionEvent(CourseEvent):
    """Связывает событие с оценённой попыткой."""

    submission: Submission

    @property
    def student_id(self) -> str:
        """Берёт идентификатор из попытки."""
        return self.submission.student_id

    def describe(self) -> str:
        """Показывает работу, попытку и балл."""
        s = self.submission
        return f"{s.laboratory_id}, попытка {s.attempt}, балл {s.score}"


@dataclass(frozen=True)
class StudentEvent(CourseEvent):
    """Основа событий, которые напрямую ссылаются на участника."""

    participant: str

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор участника."""
        return self.participant


@dataclass(frozen=True)
class AttendanceEvent(StudentEvent):
    """Фиксирует посещение занятия."""

    lesson: str

    def describe(self) -> str:
        """Называет посещённое занятие."""
        return f"Посещение занятия «{self.lesson}»"


@dataclass(frozen=True)
class CommentEvent(StudentEvent):
    """Сохраняет текст обратной связи."""

    text: str

    def describe(self) -> str:
        """Возвращает текст комментария."""
        return f"Комментарий: {self.text}"


@dataclass(frozen=True)
class DeadlineEvent(StudentEvent):
    """Устанавливает срок сдачи работы для студента."""

    laboratory_id: str
    due: date

    def describe(self) -> str:
        """Показывает дату и работу."""
        return f"Срок сдачи {self.laboratory_id} — {self.due:%d.%m.%Y}"


E = TypeVar("E", bound=CourseEvent)


class CourseJournal:
    """Хранит хронологию добавления событий курса."""

    def __init__(self) -> None:
        self._events: list[CourseEvent] = []

    def add(self, event: CourseEvent) -> None:
        """Записывает событие в конец журнала."""
        self._events.append(event)

    def __len__(self) -> int:
        """Возвращает число записей."""
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        """Обходит журнал в порядке добавления."""
        return iter(self._events)

    def __getitem__(self, index: int | slice) -> CourseEvent | list[CourseEvent]:
        """Возвращает одну запись или отдельный список записей."""
        return self._events[index]

    def __str__(self) -> str:
        """Показывает размер журнала."""
        return f"Журнал курса, событий: {len(self)}"

    def __repr__(self) -> str:
        """Показывает тип и число записей."""
        return f"CourseJournal(events={len(self)})"

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        """Выдаёт события выбранного студента."""
        for event in self:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type[E]) -> Iterator[E]:
        """Выдаёт события заданного класса и его подклассов."""
        for event in self:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict[str, int]:
        """Строит отдельный словарь частот по типам событий."""
        return dict(Counter(type(event).__name__ for event in self))


def render_timeline(events: Iterable[CourseEvent]) -> str:
    """Формирует строки шкалы по общему интерфейсу событий."""
    return "\n".join(f"{e.created_at:%Y-%m-%d %H:%M:%S} UTC | {e.student_id} | {e.describe()}"
                     for e in events)


class ScoreView:
    """Повторно обходимое представление баллов журнала."""

    def __init__(self, journal: CourseJournal) -> None:
        self.journal = journal

    def __iter__(self) -> Iterator[float]:
        """Лениво извлекает баллы из событий сдачи."""
        for event in self.journal.events_by_type(SubmissionEvent):
            yield event.submission.score


class FilteredJournalView:
    """Представление журнала с заданным условием отбора."""

    def __init__(self, journal: CourseJournal, predicate: Callable[[CourseEvent], bool]) -> None:
        self.journal = journal
        self.predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        """Начинает новый обход с проверкой предиката."""
        return (event for event in self.journal if self.predicate(event))


def is_high_score(event: CourseEvent) -> bool:
    """Выбирает попытки с оценкой от 90 баллов."""
    return isinstance(event, SubmissionEvent) and event.submission.score >= 90


if __name__ == "__main__":
    course, journal = Course(), CourseJournal()
    for student_id, name in [("S1", "Иван"), ("S2", "Анна"), ("S3", "Олег")]:
        course.add_student(Student(student_id, name))
        journal.add(AttendanceEvent(student_id, "Итераторы"))
    for student_id, attempt, score in [("S1", 1, 70), ("S2", 1, 85), ("S1", 2, 90), ("S3", 1, 95)]:
        work = Submission(student_id, "ЛР-4", attempt, score)
        course.submit(work)
        journal.add(SubmissionEvent(work))
    journal.add(CommentEvent("S1", "Вторая попытка зачтена"))
    journal.add(CommentEvent("S2", "Добавьте пример среза"))
    journal.add(DeadlineEvent("S2", "ЛР-4", date(2026, 12, 10)))

    print(journal, repr(journal), journal.summary())
    print(render_timeline(journal))
    print("Первая запись:", journal[0].describe())
    print("Последние две записи:", render_timeline(journal[-2:]))
    print("События S1:", render_timeline(journal.events_for_student("S1")))
    print("Комментарии:", render_timeline(journal.events_by_type(CommentEvent)))
    scores = ScoreView(journal)
    print("Баллы:", list(scores), "Средний:", sum(scores) / len(list(scores)), "Лучший:", max(scores))
    high = FilteredJournalView(journal, is_high_score)
    print("Высокие оценки:", render_timeline(high))
    print("Повтор:", render_timeline(high))
    print("События S3:", render_timeline(FilteredJournalView(journal, lambda e: e.student_id == "S3")))
