from sqlalchemy.orm import Session
from app.logger import logger
from app.database.models import Student, ClassRoom,TeacherHistory
from app.schemas.schemas import MyClassStudentResponse


def get_my_class_students(
    db: Session,
    grade: int,
    section: str
):

    classroom = (
        db.query(ClassRoom)
        .filter(
            ClassRoom.grade == grade,
            ClassRoom.section == section
        )
        .first()
    )

 
    if classroom is None:
        return None

   
    students = (
        db.query(Student)
        .filter(
            Student.class_room_id == classroom.class_room_id
        )
        .order_by(Student.roll_number)
        .all()
    )

    return [
        MyClassStudentResponse(
            student_id=student.student_id,
            admission_number=student.admission_number,
            roll_number=student.roll_number,
            full_name=student.full_name,
            gender=student.gender
        )

        for student in students
    ]


def get_history_class_students(
    db: Session,
    employee_id: str,
    academic_year: int,
    page: int,
    limit: int
):

    history = (
        db.query(TeacherHistory)
        .filter(
            TeacherHistory.employee_id == employee_id,
            TeacherHistory.academic_year == academic_year
        )
        .first()
    )

    if history is None:
        return None

    offset = (page - 1) * limit

    students = (
        db.query(Student)
        .filter(
            Student.class_room_id == history.class_room_id
        )
        .order_by(Student.roll_number)
        .offset(offset)
        .limit(limit)
        .all()
    )

    return [
        MyClassStudentResponse(
            student_id=student.student_id,
            admission_number=student.admission_number,
            roll_number=student.roll_number,
            full_name=student.full_name,
            gender=student.gender
        )
        for student in students
    ]