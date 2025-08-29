from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import Session
import inspect
from config import DATABASE_URL
import models
import my_select


def first_value(session, stmt):
    """Повертає перше значення з select-запиту."""
    return session.execute(stmt).scalars().first()


def print_result(title, res):
    print(f"\n=== {title} ===")
    if res is None:
        print("(порожньо)")
        return
    try:
        if isinstance(res, (list, tuple, set)):
            if not res:
                print("(порожньо)")
            else:
                for row in res:
                    print(row)
        else:
            print(res)
    except Exception:
        print(res)


def filter_kwargs_for(func, kw):
    """Залишає лише ті ключі, які справді є в сигнатурі функції."""
    try:
        params = inspect.signature(func).parameters
        return {k: v for k, v in kw.items() if k in params and v is not None}
    except Exception:
        return kw


def try_call(func, session, candidates_list):
    for cand in candidates_list:
        kwargs = filter_kwargs_for(func, cand)
        if not kwargs:
            continue
        try:
            return func(session, **kwargs)
        except TypeError:
            pass
    return func(session)


# ---------- Тільки для №12: пошук пари з оцінками + останньої дати ----------


def resolve_grade_date_column():
    """Повертає колонку дати/часу з Grade (типові назви або перша Date/DateTime)."""
    for name in [
        "date",
        "graded_at",
        "grade_date",
        "created_at",
        "updated_at",
        "timestamp",
        "dt",
        "at",
    ]:
        col = getattr(models.Grade, name, None)
        if hasattr(col, "type") and hasattr(col, "key"):
            return col
    try:
        for col in models.Grade.__table__.columns:
            if "date" in type(col.type).__name__.lower():
                return col
    except Exception:
        pass
    return None


def find_latest_group_subject_with_grades(session: Session):
    """
    Повертає (group_id, group_name, subject_id, subject_name, last_date)
    для пари група+предмет, де є оцінки (найсвіжіша дата).
    """
    date_col = resolve_grade_date_column()
    if date_col is None:
        return None

    latest_date = session.execute(select(func.max(date_col))).scalar_one_or_none()
    if latest_date is None:
        return None

    stmt = (
        select(
            models.Group.id, models.Group.name, models.Subject.id, models.Subject.name
        )
        .join(models.Student, models.Student.group_id == models.Group.id)
        .join(models.Grade, models.Grade.student_id == models.Student.id)
        .join(models.Subject, models.Subject.id == models.Grade.subject_id)
        .where(date_col == latest_date)
        .limit(1)
    )
    row = session.execute(stmt).first()
    if row:
        gid, gname, sid, sname = row
        return gid, gname, sid, sname, latest_date

    stmt2 = (
        select(
            models.Group.id,
            models.Group.name,
            models.Subject.id,
            models.Subject.name,
            func.max(date_col),
        )
        .join(models.Student, models.Student.group_id == models.Group.id)
        .join(models.Grade, models.Grade.student_id == models.Student.id)
        .join(models.Subject, models.Subject.id == models.Grade.subject_id)
        .group_by(models.Group.id, models.Subject.id)
        .order_by(func.max(date_col).desc())
        .limit(1)
    )
    row2 = session.execute(stmt2).first()
    if not row2:
        return None
    gid, gname, sid, sname, last_date = row2
    return gid, gname, sid, sname, last_date


# ---------------------------------------------------------------------------


def main():
    engine = create_engine(DATABASE_URL, echo=False)
    with Session(engine) as session:
        subject_id = first_value(session, select(models.Subject.id))
        subject_name = first_value(session, select(models.Subject.name))

        teacher_id = first_value(session, select(models.Teacher.id))
        teacher_name = first_value(session, select(models.Teacher.full_name))

        group_id = first_value(session, select(models.Group.id))
        group_name = first_value(session, select(models.Group.name))

        student_id = first_value(session, select(models.Student.id))
        student_name = first_value(session, select(models.Student.full_name))

        # 1
        print_result(
            "1. Топ-5 студентів за середнім балом", my_select.select_1(session)
        )

        # 2
        res = try_call(
            my_select.select_2,
            session,
            [
                {"subject_name": subject_name},
                {"name": subject_name},
                {"subject": subject_name},
                {"subject_id": subject_id},
            ],
        )
        print_result("2. Студент із найвищим середнім балом по предмету", res)

        # 3
        res = try_call(
            my_select.select_3,
            session,
            [
                {"subject_name": subject_name},
                {"name": subject_name},
                {"subject": subject_name},
                {"subject_id": subject_id},
            ],
        )
        print_result("3. Середній бал у групах з певного предмета", res)

        # 4
        print_result("4. Середній бал на потоці", my_select.select_4(session))

        # 5
        res = try_call(
            my_select.select_5,
            session,
            [
                {"teacher_name": teacher_name},
                {"teacher_full_name": teacher_name},
                {"full_name": teacher_name},
                {"teacher_id": teacher_id},
            ],
        )
        print_result("5. Курси, які читає певний викладач", res)

        # 6
        res = try_call(
            my_select.select_6,
            session,
            [
                {"group_name": group_name},
                {"name": group_name},
                {"group_id": group_id},
            ],
        )
        print_result("6. Список студентів у певній групі", res)

        # 7
        res = try_call(
            my_select.select_7,
            session,
            [
                {"group_name": group_name, "subject_name": subject_name},
                {"group_id": group_id, "subject_id": subject_id},
            ],
        )
        print_result("7. Оцінки студентів у групі з предмета", res)

        # 8
        res = try_call(
            my_select.select_8,
            session,
            [
                {"teacher_name": teacher_name},
                {"teacher_full_name": teacher_name},
                {"full_name": teacher_name},
                {"teacher_id": teacher_id},
            ],
        )
        print_result("8. Середній бал, який ставить певний викладач", res)

        # 9
        res = try_call(
            my_select.select_9,
            session,
            [
                {"student_name": student_name},
                {"student_full_name": student_name},
                {"full_name": student_name},
                {"student_id": student_id},
            ],
        )
        print_result("9. Курси, які відвідує певний студент", res)

        # 10
        res = try_call(
            my_select.select_10,
            session,
            [
                {"student_name": student_name, "teacher_name": teacher_name},
                {"student_full_name": student_name, "teacher_full_name": teacher_name},
                {"full_name": student_name, "teacher_name": teacher_name},
                {"student_id": student_id, "teacher_id": teacher_id},
            ],
        )
        print_result("10. Курси, які певному студенту читає певний викладач", res)

        # ------------------ Додаткові ------------------

        # 11
        func11 = (
            getattr(my_select, "extra_1", None)
            or getattr(my_select, "select_extra_1", None)
            or getattr(my_select, "extra_teacher_student_avg", None)
            or getattr(my_select, "select_teacher_student_avg", None)
        )
        if func11:
            res = try_call(
                func11,
                session,
                [
                    {"teacher_name": teacher_name, "student_name": student_name},
                    {
                        "teacher_full_name": teacher_name,
                        "student_full_name": student_name,
                    },
                    {"teacher_id": teacher_id, "student_id": student_id},
                ],
            )
            print_result(
                "11. Середній бал, який певний викладач ставить певному студентові", res
            )

        # 12
        func12 = (
            getattr(my_select, "extra_2", None)
            or getattr(my_select, "select_extra_2", None)
            or getattr(my_select, "extra_last_lesson_grades", None)
            or getattr(my_select, "select_last_lesson_grades", None)
        )
        if func12:
            pick = find_latest_group_subject_with_grades(session)
            if pick:
                gid, gname, sid, sname, last_date = pick
                res = try_call(
                    func12,
                    session,
                    [
                        {
                            "group_name": gname,
                            "subject_name": sname,
                            "lesson_date": last_date,
                        },
                        {"group_id": gid, "subject_id": sid, "lesson_date": last_date},
                        {
                            "group_name": gname,
                            "subject_name": sname,
                        },
                        {"group_id": gid, "subject_id": sid},
                    ],
                )
            else:
                res = try_call(
                    func12,
                    session,
                    [
                        {"group_name": group_name, "subject_name": subject_name},
                        {"group_id": group_id, "subject_id": subject_id},
                    ],
                )
            print_result(
                "12. Оцінки студентів у групі з предмета на останньому занятті", res
            )


if __name__ == "__main__":
    main()
