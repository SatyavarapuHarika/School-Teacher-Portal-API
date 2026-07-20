from sqlalchemy.orm import Session
from app.logger import logger
from app.database.models import User, ClassRoom
from app.schemas.schemas import TeacherProfileResponse

def get_teacher_profile(db: Session, employee_id: str):

    teacher = (
        db.query(User)
        .filter(User.employee_id == employee_id)
        .first()
    )

    if teacher is None:
        return None

    classroom = (
        db.query(ClassRoom)
        .filter(ClassRoom.class_teacher_id == teacher.employee_id)
        .first()
    )

    class_teacher_of = None

    if classroom:
        class_teacher_of = f"{classroom.grade}-{classroom.section}"

    return TeacherProfileResponse(
        # user_id=teacher.user_id,
        employee_id=teacher.employee_id,
        full_name=teacher.full_name,
        email=teacher.email,
        phone=teacher.phone,
        role=teacher.role,
        class_teacher_of=class_teacher_of
    )