from sqlalchemy import Column, Integer, String, Date, ForeignKey, UniqueConstraint,TIMESTAMP, func
from .database import Base
from sqlalchemy.orm import relationship


class User(Base):
    __tablename__ = "users"
    # user_id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String(20), primary_key=True,index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    phone = Column(String(15))
    # role = Column(String(20), nullable=False)



class ClassRoom(Base):
    __tablename__ = "class_rooms"
    class_room_id = Column(Integer, primary_key=True, index=True)
    grade = Column(Integer, nullable=False)
    section = Column(String(10), nullable=False)
    class_teacher_id = Column(Integer,ForeignKey("users.user_id"),nullable=False)


class TeacherHistory(Base):
    __tablename__ = "teacher_history"
    history_id = Column(Integer,primary_key=True,index=True)
    employee_id = Column(String(20),ForeignKey("users.employee_id"),nullable=False)
    class_room_id = Column(Integer,ForeignKey("class_rooms.class_room_id"),nullable=False)
    academic_year = Column(Integer,nullable=False)

class Student(Base):
    __tablename__ = "student_profiles"
    student_id = Column(Integer, primary_key=True, index=True)
    admission_number = Column(String(20), unique=True, nullable=False)
    roll_number = Column(Integer, nullable=False)
    full_name = Column(String(100), nullable=False)
    gender = Column(String(10))
    dob = Column(String(20))
    # parent_name = Column(String(100))
    # parent_phone = Column(String(15))
    address = Column(String(255))
    class_room_id = Column(Integer,ForeignKey("class_rooms.class_room_id"),nullable=False)

class Parent(Base):
    __tablename__ = "parents"

    parent_id = Column(Integer, primary_key=True, index=True)
    parent_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    phone = Column(String(15), nullable=False)
    student_id = Column(
        Integer,
        ForeignKey("student_profiles.student_id"),
        nullable=False
    )

class Subject(Base):
    __tablename__ = "subjects"
    subject_id = Column(Integer, primary_key=True, index=True)
    subject_name = Column(String(100), nullable=False, unique=True)
    subject_code = Column(String(20), nullable=False, unique=True)

class Exam(Base):
    __tablename__ = "exams"
    exam_id = Column(Integer, primary_key=True, index=True)
    exam_name = Column(String(100), nullable=False)
    academic_year = Column(String(20), nullable=False)

class Attendance(Base):
    __tablename__ = "attendance_records"
    attendance_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer,ForeignKey("student_profiles.student_id"),nullable=False)
    attendance_date = Column(Date, nullable=False)
    status = Column(String(10), nullable=False)
    __table_args__ = (UniqueConstraint("student_id","attendance_date",name="unique_student_date"),)

class Marks(Base):
    __tablename__ = "marks"
    mark_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer,ForeignKey("student_profiles.student_id"),nullable=False)
    # teacher_id = Column(Integer,ForeignKey("users.user_id"),nullable=False)
    class_room_id = Column(Integer,ForeignKey("class_rooms.class_room_id"),nullable=False)
    subject_id = Column(Integer,ForeignKey("subjects.subject_id"),nullable=False)
    exam_id = Column(Integer,ForeignKey("exams.exam_id"),nullable=False)
    maximum_marks = Column(Integer)
    obtained_marks = Column(Integer)
    grade = Column(String(5))
 

class Announcement(Base):
    __tablename__ = "announcements"
    announcement_id = Column(Integer, primary_key=True, index=True)
    # teacher_id = Column(Integer,ForeignKey("users.user_id"),nullable=False)
    title = Column(String(100), nullable=False)
    description = Column(String(500), nullable=False)
    created_at = Column(Date, nullable=False)


class Fee(Base):
    __tablename__ = "fees"
    fee_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer,ForeignKey("student_profiles.student_id"),nullable=False)
    total_fee = Column(Integer)
    paid_amount = Column(Integer)
    due_amount = Column(Integer)
    status = Column(String(20))



class Module(Base):
    __tablename__ = "modules"
    module_id = Column(Integer, primary_key=True, index=True)
    module_name = Column(String(100), nullable=False)
    parent_module_id = Column(Integer,ForeignKey("modules.module_id"),nullable=True)
    created_at = Column(TIMESTAMP,server_default=func.now())
    updated_at = Column(TIMESTAMP,server_default=func.now(),onupdate=func.now())


class RoleModule(Base):
    __tablename__ = "role_modules"
    role_module_id = Column(Integer, primary_key=True, index=True)
    role_id = Column(Integer,ForeignKey("roles.role_id"),nullable=False)
    module_id = Column(Integer,ForeignKey("modules.module_id"),nullable=False)
    created_at = Column(TIMESTAMP,server_default=func.now())
    updated_at = Column(TIMESTAMP,server_default=func.now(),onupdate=func.now())

class Role(Base):
    __tablename__ = "roles"

    role_id = Column(Integer, primary_key=True, index=True)
    role_name = Column(String(50), unique=True, nullable=False)