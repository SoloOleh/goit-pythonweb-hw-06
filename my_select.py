from typing import List, Tuple, Optional
from sqlalchemy import func, select, desc
from sqlalchemy.orm import Session
from models import Student, Group, Teacher, Subject, Grade


# 1. 5 студентів із найбільшим середнім балом з усіх предметів.
def select_1(session: Session) -> List[Tuple[str, float]]:
    q = (
        session.query(
            Student.full_name, func.round(func.avg(Grade.value), 2).label("avg")
        )
        .join(Grade, Grade.student_id == Student.id)
        .group_by(Student.id)
        .order_by(desc("avg"))
        .limit(5)
    )
    return q.all()


# 2. Cтудент із найвищим середнім балом з певного предмета.
def select_2(session: Session, subject_name: str) -> Optional[Tuple[str, float]]:
    q = (
        session.query(
            Student.full_name, func.round(func.avg(Grade.value), 2).label("avg")
        )
        .join(Grade, Grade.student_id == Student.id)
        .join(Subject, Grade.subject_id == Subject.id)
        .filter(Subject.name == subject_name)
        .group_by(Student.id)
        .order_by(desc("avg"))
        .limit(1)
    )
    return q.first()


# 3. Cередній бал у групах з певного предмета.
def select_3(session: Session, subject_name: str) -> List[Tuple[str, float]]:
    q = (
        session.query(Group.name, func.round(func.avg(Grade.value), 2).label("avg"))
        .join(Student, Student.group_id == Group.id)
        .join(Grade, Grade.student_id == Student.id)
        .join(Subject, Grade.subject_id == Subject.id)
        .filter(Subject.name == subject_name)
        .group_by(Group.id)
        .order_by(Group.name)
    )
    return q.all()


# 4. Cередній бал на потоці (по всій таблиці оцінок).
def select_4(session: Session) -> float:
    (avg,) = session.query(func.round(func.avg(Grade.value), 2)).one()
    return float(avg or 0)


# 5. Список курсів що читає певний викладач.
def select_5(session: Session, teacher_name: str) -> List[str]:
    q = (
        session.query(Subject.name)
        .join(Teacher, Subject.teacher_id == Teacher.id)
        .filter(Teacher.full_name == teacher_name)
        .order_by(Subject.name)
    )
    return [name for (name,) in q.all()]


# 6. Список студентів у певній групі.
def select_6(session: Session, group_name: str) -> List[str]:
    q = (
        session.query(Student.full_name)
        .join(Group, Student.group_id == Group.id)
        .filter(Group.name == group_name)
        .order_by(Student.full_name)
    )
    return [name for (name,) in q.all()]


# 7. Оцінки студентів у окремій групі з певного предмета.
def select_7(
    session: Session, group_name: str, subject_name: str
) -> List[Tuple[str, int]]:
    q = (
        session.query(Student.full_name, Grade.value)
        .join(Group, Student.group_id == Group.id)
        .join(Grade, Grade.student_id == Student.id)
        .join(Subject, Grade.subject_id == Subject.id)
        .filter(Group.name == group_name, Subject.name == subject_name)
        .order_by(Student.full_name)
    )
    return q.all()


# 8. Середній бал, який ставить певний викладач зі своїх предметів.
def select_8(session: Session, teacher_name: str) -> float:
    (avg,) = (
        session.query(func.round(func.avg(Grade.value), 2))
        .join(Subject, Grade.subject_id == Subject.id)
        .join(Teacher, Subject.teacher_id == Teacher.id)
        .filter(Teacher.full_name == teacher_name)
        .one()
    )
    return float(avg or 0)


# 9. Список курсів, які відвідує певний студент.
def select_9(session: Session, student_name: str) -> List[str]:
    q = (
        session.query(Subject.name)
        .join(Grade, Grade.subject_id == Subject.id)
        .join(Student, Grade.student_id == Student.id)
        .filter(Student.full_name == student_name)
        .distinct()
        .order_by(Subject.name)
    )
    return [name for (name,) in q.all()]


# 10. Список курсів, які певному студенту читає певний викладач.
def select_10(session: Session, student_name: str, teacher_name: str) -> List[str]:
    q = (
        session.query(Subject.name)
        .join(Teacher, Subject.teacher_id == Teacher.id)
        .join(Grade, Grade.subject_id == Subject.id)
        .join(Student, Grade.student_id == Student.id)
        .filter(Student.full_name == student_name, Teacher.full_name == teacher_name)
        .distinct()
        .order_by(Subject.name)
    )
    return [name for (name,) in q.all()]


# ---- Додаткове завдання ----


# 11. Середній бал, який певний викладач ставить певному студентові.
def extra_avg_by_teacher_for_student(
    session: Session, teacher_name: str, student_name: str
) -> float:
    (avg,) = (
        session.query(func.round(func.avg(Grade.value), 2))
        .join(Subject, Grade.subject_id == Subject.id)
        .join(Teacher, Subject.teacher_id == Teacher.id)
        .join(Student, Grade.student_id == Student.id)
        .filter(Teacher.full_name == teacher_name, Student.full_name == student_name)
        .one()
    )
    return float(avg or 0)


# 12. Оцінки студентів у певній групі з певного предмета на останньому занятті.
def extra_last_lesson_grades(session: Session, group_name: str, subject_name: str):
    subq = (
        session.query(func.max(Grade.date_received))
        .join(Subject, Grade.subject_id == Subject.id)
        .filter(Subject.name == subject_name)
        .scalar_subquery()
    )

    q = (
        session.query(Student.full_name, Grade.value, Grade.date_received)
        .join(Group, Student.group_id == Group.id)
        .join(Grade, Grade.student_id == Student.id)
        .join(Subject, Grade.subject_id == Subject.id)
        .filter(
            Group.name == group_name,
            Subject.name == subject_name,
            Grade.date_received == subq,
        )
        .order_by(Student.full_name)
    )
    return q.all()


if __name__ == "__main__":
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from config import DATABASE_URL

    engine = create_engine(DATABASE_URL, echo=False)
    with Session(engine) as s:
        print("Top 5 students:", select_1(s))
