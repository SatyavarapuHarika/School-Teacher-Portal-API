from sqlalchemy.orm import Session
from sqlalchemy import extract
from app.logger import logger
from app.database.models import Attendance, Student

from app.schemas.schemas import (
    AttendanceCreate,
    AttendanceCreateResponse,
    MonthlyAttendanceResponse
)


def create_attendance(db: Session,attendance_data: AttendanceCreate):
    logger.info(
    "Saving attendance for date=%s",
    attendance_data.attendance_date)

    attendance_records = []
    for student in attendance_data.attendance:
        new_record = Attendance(student_id=student.student_id,attendance_date=attendance_data.attendance_date,status=student.status)
        attendance_records.append(new_record)
    try:
        db.add_all(attendance_records)
        db.commit()
        logger.info("Attendance saved successfully for %s students",len(attendance_records))
    except Exception:
        db.rollback()
        raise
    return AttendanceCreateResponse(message="Attendance saved successfully",total_students=len(attendance_records))


def get_monthly_attendance(db: Session,student_id: int,month: int,year: int):
    student = (db.query(Student).filter(Student.student_id == student_id).first())
    if student is None:
        return None
    attendance_records = (db.query(Attendance).filter(Attendance.student_id == student_id,extract("month",Attendance.attendance_date) == month,extract("year",Attendance.attendance_date) == year).all())
    total_classes = len(attendance_records)

    present = sum(
        1
        for record in attendance_records
        if record.status.lower() == "present"
    )

    absent = sum(
        1
        for record in attendance_records
        if record.status.lower() == "absent"
    )

    if total_classes == 0:

        percentage = 0.0

    else:

        percentage = round(
            (present / total_classes) * 100,
            2
        )

    return MonthlyAttendanceResponse(
        student_id=student.student_id,
        student_name=student.full_name,
        month=month,
        year=year,
        total_classes=total_classes,
        present=present,
        absent=absent,
        percentage=percentage
    )