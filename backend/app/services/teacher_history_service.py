from sqlalchemy.orm import Session
from app.logger import logger
from app.database.models import (
    TeacherHistory,
    ClassRoom
)

from app.schemas.schemas import (
    TeacherHistoryResponse
)


def get_teacher_history(
    db: Session,
    employee_id: str,
    academic_year: int
):

    history = (
        db.query(
            TeacherHistory,
            ClassRoom
        )
        .join(
            ClassRoom,
            TeacherHistory.class_room_id
            == ClassRoom.class_room_id
        )
        .filter(
            TeacherHistory.employee_id
            == employee_id,

            TeacherHistory.academic_year
            == academic_year
        )
        .first()
    )

    if history is None:
        return None

    teacher_history, classroom = history

    return TeacherHistoryResponse(
        employee_id=teacher_history.employee_id,
        academic_year=
        teacher_history.academic_year,
        grade=str(classroom.grade),
        section=classroom.section,
        # class_name=(
        #     f"{classroom.grade}-"
        #     f"{classroom.section}"
        # )
    )