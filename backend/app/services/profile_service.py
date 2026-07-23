# from sqlalchemy.orm import Session
# from app.logger import logger
# from app.database.models import User, ClassRoom
# from app.schemas.schemas import TeacherProfileResponse

# def get_teacher_profile(db: Session, employee_id: str):

#     teacher = (
#         db.query(User)
#         .filter(User.employee_id == employee_id)
#         .first()
#     )

#     if teacher is None:
#         return None

#     classroom = (
#         db.query(ClassRoom)
#         .filter(ClassRoom.class_teacher_id == teacher.employee_id)
#         .first()
#     )

#     class_teacher_of = None

#     if classroom:
#         class_teacher_of = f"{classroom.grade}-{classroom.section}"

#     return TeacherProfileResponse(
#         # user_id=teacher.user_id,
#         employee_id=teacher.employee_id,
#         full_name=teacher.full_name,
#         email=teacher.email,
#         phone=teacher.phone,
#         # role=teacher.role,
#         class_teacher_of=class_teacher_of
#     )



from sqlalchemy.orm import Session

from app.database.models import User, Student, Parent, ClassRoom
from app.schemas.schemas import (
    TeacherProfileResponse,
    MyClassStudentResponse,
    ParentProfileResponse,
    ProfileResponse,
    UserRole,
)

TEACHER_MODULES = [
    "Dashboard",
    "My Class",
    "Teaching Classes",
    "Attendance",
    "Marks",
    "Assignments",
    "Announcements",
    "Calendar",
    "Timetable",
]

STUDENT_MODULES = [
    "Dashboard",
    "Attendance",
    "Marks",
    "Assignments",
    "Announcements",
    "Results",
    "Fees",
    "Timetable",
]

PARENT_MODULES = [
    "Dashboard",
    "Child Attendance",
    "Child Marks",
    "Assignments",
    "Announcements",
    "Results",
    "Fees",
]


def get_profile(db: Session, role: UserRole, id: int):

    if role == UserRole.Teacher:

        teacher = (
            db.query(User)
            .filter(User.employee_id == id)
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

        profile = TeacherProfileResponse(
            employee_id=teacher.employee_id,
            full_name=teacher.full_name,
            email=teacher.email,
            phone=teacher.phone,
            class_teacher_of=class_teacher_of,
        )

        return ProfileResponse(
            role=role,
            profile=profile,
            accessible_modules=TEACHER_MODULES,
        )

    elif role == UserRole.Student:

        student = (
            db.query(Student)
            .filter(Student.student_id == id)
            .first()
        )

        if student is None:
            return None

        profile = MyClassStudentResponse(
            student_id=student.student_id,
            admission_number=student.admission_number,
            roll_number=student.roll_number,
            full_name=student.full_name,
            gender=student.gender,
        )

        return ProfileResponse(
            role=role,
            profile=profile,
            accessible_modules=STUDENT_MODULES,
        )

    elif role == UserRole.Parent:

        parent = (
            db.query(Parent)
            .filter(Parent.parent_id == id)
            .first()
        )

        if parent is None:
            return None

        profile = ParentProfileResponse(
            parent_id=parent.parent_id,
            parent_name=parent.parent_name,
            email=parent.email,
            phone=parent.phone,
            student_id=parent.student_id,
        )

        return ProfileResponse(
            role=role,
            profile=profile,
            accessible_modules=PARENT_MODULES,
        )

    return None