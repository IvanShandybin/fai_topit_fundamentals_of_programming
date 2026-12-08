from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Submission:
    """Одна оценённая попытка сдачи лабораторной работы."""

    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self) -> None:
        """Проверяет идентификаторы, номер попытки и оценку."""
        if not self.student_id.strip() or not self.laboratory_id.strip():
            raise ValueError("Идентификаторы не могут быть пустыми")
        if type(self.attempt) is not int or self.attempt < 1:
            raise ValueError("Номер попытки должен быть положительным целым числом")
        if not 0 <= self.score <= 100:
            raise ValueError("Допустимый балл — от 0 до 100")


class Student:
    """Собирает попытки одного студента и вычисляет его результаты."""

    def __init__(self, student_id: str, name: str) -> None:
        if not self.is_valid_id(student_id) or not name.strip():
            raise ValueError("Укажите идентификатор и имя студента")
        self._student_id = student_id
        self.name = name.strip()
        self._submissions: list[Submission] = []

    @property
    def student_id(self) -> str:
        """Возвращает постоянный идентификатор студента."""
        return self._student_id

    @staticmethod
    def is_valid_id(student_id: str) -> bool:
        """Проверяет, что идентификатор содержит непустой текст."""
        return isinstance(student_id, str) and bool(student_id.strip())

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        """Создаёт студента, убирая лишние пробелы в полном имени."""
        return cls(student_id, " ".join(full_name.split()))

    def add_submission(self, submission: Submission) -> None:
        """Добавляет попытку, принадлежащую этому студенту."""
        if submission.student_id != self.student_id:
            raise ValueError("Работа принадлежит другому студенту")
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple[Submission, ...]:
        """Возвращает неизменяемый снимок попыток."""
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        """Вычисляет среднее всех попыток или ноль при их отсутствии."""
        return sum(s.score for s in self) / len(self) if self else 0.0

    def best_score(self, laboratory_id: str) -> float | None:
        """Находит лучший балл по работе или возвращает None."""
        return max((s.score for s in self if s.laboratory_id == laboratory_id), default=None)

    def sorted_submissions(self) -> list[Submission]:
        """Сортирует копию по номеру попытки, при равенстве — по убыванию балла."""
        return sorted(self, key=lambda s: (s.attempt, -s.score))

    def __iter__(self) -> Iterator[Submission]:
        """Обходит попытки в порядке добавления."""
        return iter(self._submissions)

    def __len__(self) -> int:
        """Возвращает количество попыток."""
        return len(self._submissions)

    def __str__(self) -> str:
        """Показывает имя и идентификатор."""
        return f"{self.name} ({self.student_id})"

    def __repr__(self) -> str:
        """Показывает регистрационные данные студента."""
        return f"Student(student_id={self.student_id!r}, name={self.name!r})"


class Course:
    """Регистрирует студентов и принимает их работы."""

    def __init__(self) -> None:
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        """Регистрирует студента с уникальным идентификатором."""
        if student.student_id in self:
            raise ValueError("Студент уже зарегистрирован")
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        """Находит студента по идентификатору, при отсутствии возбуждает KeyError."""
        return self._students[student_id]

    def submit(self, submission: Submission) -> None:
        """Передаёт попытку зарегистрированному автору."""
        self.get_student(submission.student_id).add_submission(submission)

    def top_students(self, limit: int = 3) -> list[Student]:
        """Выбирает лидеров по среднему баллу с учётом всех попыток."""
        if limit < 0:
            raise ValueError("Лимит должен быть неотрицательным")
        return sorted(self, key=lambda s: s.average_score, reverse=True)[:limit]

    def __contains__(self, student_id: object) -> bool:
        """Проверяет регистрацию по идентификатору."""
        return student_id in self._students

    def __len__(self) -> int:
        """Возвращает число зарегистрированных студентов."""
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        """Обходит студентов в порядке регистрации."""
        return iter(self._students.values())


if __name__ == "__main__":
    course = Course()
    student = Student.from_full_name("S1", "  Иван   Шандыбин ")
    course.add_student(student)
    course.add_student(Student("S2", "Анна"))
    for work in [Submission("S1", "ЛР-4", 1, 70), Submission("S1", "ЛР-4", 2, 90),
                 Submission("S1", "ЛР-3", 1, 80), Submission("S2", "ЛР-4", 1, 85)]:
        course.submit(work)
    print(str(student), repr(student), student.submissions)
    print("Равенство:", student.submissions[0] == Submission("S1", "ЛР-4", 1, 70))
    print("Сортировка:", [s.score for s in student.sorted_submissions()])
    print("Исходный порядок:", [s.score for s in student])
    print("Попыток, средний, лучший:", len(student), student.average_score, student.best_score("ЛР-4"))
    print("На курсе:", len(course), "S1" in course, next(iter(course)))
    print("Рейтинг:", [s.name for s in course.top_students()])
