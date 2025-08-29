from datetime import date
from typing import Optional

from sqlalchemy import ForeignKey, String, Date, Integer, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Group(Base):
    __tablename__ = "groups"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)

    students: Mapped[list["Student"]] = relationship(back_populates="group")

    def __repr__(self) -> str:
        return f"<Group id={self.id} name={self.name!r}>"


class Teacher(Base):
    __tablename__ = "teachers"
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)

    subjects: Mapped[list["Subject"]] = relationship(back_populates="teacher")

    def __repr__(self) -> str:
        return f"<Teacher id={self.id} name={self.full_name!r}>"


class Subject(Base):
    __tablename__ = "subjects"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id", ondelete="CASCADE"))
    teacher: Mapped["Teacher"] = relationship(back_populates="subjects")

    grades: Mapped[list["Grade"]] = relationship(back_populates="subject")

    def __repr__(self) -> str:
        return f"<Subject id={self.id} name={self.name!r} teacher_id={self.teacher_id}>"


class Student(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    group_id: Mapped[Optional[int]] = mapped_column(ForeignKey("groups.id", ondelete="SET NULL"), nullable=True)

    group: Mapped[Optional["Group"]] = relationship(back_populates="students")
    grades: Mapped[list["Grade"]] = relationship(back_populates="student")

    def __repr__(self) -> str:
        return f"<Student id={self.id} name={self.full_name!r} group_id={self.group_id}>"


class Grade(Base):
    __tablename__ = "grades"
    __table_args__ = (UniqueConstraint("student_id", "subject_id", "date_received",
                                       name="uq_grade_per_day"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    value: Mapped[int] = mapped_column(Integer, nullable=False)  # 1..12
    date_received: Mapped[date] = mapped_column(Date, nullable=False)

    student_id: Mapped[int] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"))
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"))

    student: Mapped["Student"] = relationship(back_populates="grades")
    subject: Mapped["Subject"] = relationship(back_populates="grades")

    def __repr__(self) -> str:
        return (f"<Grade id={self.id} student_id={self.student_id} "
                f"subject_id={self.subject_id} value={self.value} date={self.date_received}>")

