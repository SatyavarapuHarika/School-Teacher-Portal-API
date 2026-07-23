from datetime import date
from pydantic import (BaseModel,field_validator)

from enum import Enum
from typing import Union

class SortBy(str, Enum):
    rank = "rank"
    roll_number = "roll_number"


class TeacherProfileResponse(BaseModel):
    # user_id: int
    employee_id: str
    full_name: str
    email: str
    phone: str | None = None
    # role: str
    class_teacher_of: str | None = None

class TeacherHistoryResponse(BaseModel):
    employee_id: str
    academic_year: int
    grade: str
    section: str
    # class_name: str


class MyClassStudentResponse(BaseModel):
    student_id: int
    admission_number: str
    roll_number: int
    full_name: str
    gender: str


class ParentProfileResponse(BaseModel):
    parent_id: int
    parent_name: str
    email: str
    phone: str
    student_id: int


class UserRole(str, Enum):
    Teacher = "Teacher"
    Student = "Student"
    Parent = "Parent"


class ProfileResponse(BaseModel):
    role: str
    profile: Union[
        TeacherProfileResponse,
        MyClassStudentResponse,
        ParentProfileResponse
    ]
    accessible_modules: list[str]

class StudentAttendance(BaseModel):
    student_id: int
    status: str
    @field_validator("student_id")
    @classmethod
    def validate_student_id(cls,value: int):
        if value <= 0:
            raise ValueError("Student ID must be greater than 0")
        return value
    @field_validator("status")
    @classmethod
    def validate_status(cls,value: str):
        value = value.strip().capitalize()
        if value not in ["Present","Absent"]:
            raise ValueError("Status must be Present or Absent")
        return value

class AttendanceCreate(BaseModel):
    attendance_date: date
    attendance: list[StudentAttendance]
class AttendanceCreateResponse(BaseModel):
    message: str
    total_students: int
class MonthlyAttendanceResponse(BaseModel):
    student_id: int
    student_name: str
    month: int
    year: int
    total_classes: int
    present: int
    absent: int
    percentage: float


class MarkDetail(BaseModel):
    subject: str
    exam: str
    maximum_marks: int
    obtained_marks: int
    grade: str | None = None

class MarksResponse(BaseModel):
    student_id: int
    student_name: str
    marks: list[MarkDetail]

class StudentMarkCreate(BaseModel):
    student_id: int
    obtained_marks: int

    @field_validator("student_id")
    @classmethod
    def validate_student_id(cls, value: int):
        if value <= 0:
            raise ValueError(
                "Student ID must be greater than 0"
            )

        return value


class MarksCreate(BaseModel):
    grade: str
    section: str
    subject_id: int
    exam_id: int
    maximum_marks: int
    marks: list[StudentMarkCreate]

    @field_validator("maximum_marks")
    @classmethod
    def validate_maximum_marks(cls, value: int):
        if value <= 0:
            raise ValueError(
                "Maximum marks must be greater than 0"
            )

        return value


class MarksCreateResponse(BaseModel):
    message: str
    grade: str
    section: str
    subject: str
    exam: str
    total_students: int


class AnnouncementResponse(BaseModel):
    announcement_id: int
    title: str
    description: str
    created_at: date

class AnnouncementCreate(BaseModel):
    title: str
    description: str
    created_at: date

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str):
        value = value.strip()

        if not value:
            raise ValueError(
                "Title cannot be empty"
            )

        return value

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str):
        value = value.strip()

        if not value:
            raise ValueError(
                "Description cannot be empty"
            )

        return value


class AnnouncementCreateResponse(BaseModel):
    announcement_id: int
    title: str
    description: str
    created_at: date


class FeeResponse(BaseModel):
    student_id: int
    student_name: str
    total_fee: int
    paid_amount: int
    due_amount: int
    status: str

class FeePaymentUpdate(BaseModel):
    payment_amount: int
    @field_validator("payment_amount")
    @classmethod
    def validate_payment_amount(cls,value: int):
        if value <= 0:
            raise ValueError("Payment amount must be greater than 0")
        return value
    

class SubjectMark(BaseModel):
    subject_name: str
    obtained_marks: int
    maximum_marks: int

class StudentExamResult(BaseModel):
    rank: int
    student_id: int
    roll_number: int
    student_name: str

    subjects: list[SubjectMark]

    total_obtained_marks: int
    total_maximum_marks: int
    overall_percentage: float

class ClassExamResultsResponse(BaseModel):
    grade: int
    section: str
    exam_id: int
    total_students: int
    current_page: int
    limit: int
    total_pages: int
    results: list[StudentExamResult]



class OverallStudentResult(BaseModel):
    rank: int
    student_id: int
    roll_number: int
    student_name: str

    unit_test_1_percentage: float
    unit_test_2_percentage: float
    mid_term_percentage: float
    final_exam_percentage: float

    overall_percentage: float
    overall_grade: str
    academic_performance: str


class OverallAcademicResponse(BaseModel):
    grade: int
    section: str
    total_students: int
    current_page: int
    limit: int
    total_pages: int
    results: list[OverallStudentResult]