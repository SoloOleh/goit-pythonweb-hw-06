import random
from datetime import date, timedelta

from faker import Faker
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from config import DATABASE_URL
from models import Base, Group, Teacher, Subject, Student, Grade

fake = Faker()


def seed():
    engine = create_engine(DATABASE_URL, echo=False)
    Base.metadata.create_all(engine)

    num_students = random.randint(30, 50)
    num_groups = 3
    num_subjects = random.randint(5, 8)
    num_teachers = random.randint(3, 5)

    with Session(engine) as session:
        groups = [Group(name=f"GR-{i+1:02d}") for i in range(num_groups)]
        session.add_all(groups)

        teachers = [Teacher(full_name=fake.name()) for _ in range(num_teachers)]
        session.add_all(teachers)
        session.flush()

        subject_names = set()
        while len(subject_names) < num_subjects:
            subject_names.add(fake.job())
        subjects = [
            Subject(name=name, teacher=random.choice(teachers))
            for name in subject_names
        ]
        session.add_all(subjects)
        session.flush()

        students = [
            Student(full_name=fake.name(), group=random.choice(groups))
            for _ in range(num_students)
        ]
        session.add_all(students)
        session.flush()

        today = date.today()
        range_days = 180
        for st in students:
            used = set()
            total_grades = random.randint(10, 20)
            for _ in range(total_grades):
                subj = random.choice(subjects)
                for _attempt in range(range_days + 10):
                    when = today - timedelta(days=random.randint(0, range_days))
                    key = (subj.id, when)
                    if key not in used:
                        used.add(key)
                        break
                value = random.randint(6, 12)
                session.add(
                    Grade(student=st, subject=subj, value=value, date_received=when)
                )

        session.commit()
        print(
            f"Seeded: {len(groups)} groups, {len(teachers)} teachers, "
            f"{len(subjects)} subjects, {len(students)} students, "
            f"{session.query(Grade).count()} grades"
        )


if __name__ == "__main__":
    seed()
