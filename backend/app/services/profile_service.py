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
from app.logger import logger
from app.database.models import User, Student, Parent, ClassRoom, Module, Role, RoleModule 
from app.schemas.schemas import (
    TeacherProfileResponse,
    MyClassStudentResponse,
    ParentProfileResponse,
    ProfileResponse,
    UserRole,

)


def get_accessible_modules(db, role_name: str):
    logger.info(f"Fetching accessible modules for role: {role_name}")


    modules = (
        db.query(Module)
        .join(
            RoleModule,
            Module.module_id == RoleModule.module_id
        )
        .join(
            Role,
            Role.role_id == RoleModule.role_id
        )
        .filter(
            Role.role_name == role_name,
            Module.parent_module_id == None
        )
        .all()
    )

    logger.info(f"{len(modules)} modules found for role '{role_name}'")

    return [
        module.module_name
        for module in modules
    ]

def get_profile(db: Session, role: UserRole, id: int):
    logger.info(f"Profile request received for role: {role}")

    if role == UserRole.Teacher:
        logger.info(f"Fetching Teacher profile")


        teacher = (
            db.query(User)
            .filter(User.employee_id == id)
            .first()
        )
        if teacher:
            logger.info(f"Teacher profile found: {teacher.employee_id}")
        
        if teacher is None:
            return None
        if not teacher:
            logger.warning(f"Teacher profile not found")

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
            accessible_modules=get_accessible_modules(db,"Teacher"),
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
            accessible_modules=get_accessible_modules(db,"Student"),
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
            accessible_modules=get_accessible_modules(db,"Parent"),
        )

    return None