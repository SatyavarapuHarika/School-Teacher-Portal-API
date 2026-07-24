from fastapi import FastAPI, Depends,HTTPException
from sqlalchemy.orm import Session
from app.logger import logger
from typing import Union


from app.database.database import get_db
from app.schemas.schemas import (
    TeacherProfileResponse,
    MyClassStudentResponse,
    ParentProfileResponse,
    ProfileResponse,
    UserRole,
    AttendanceCreate,
    AttendanceCreateResponse,
    MonthlyAttendanceResponse,
    MarksResponse,
    MarksCreate,
    MarksCreateResponse,
    AnnouncementResponse,
    AnnouncementCreate,
    AnnouncementCreateResponse,
    FeeResponse,
    FeePaymentUpdate,
    TeacherHistoryResponse,
    ClassExamResultsResponse,
    OverallAcademicResponse,
    SortBy
)
from app.services.profile_service import get_profile
from app.services.student_service import get_my_class_students,get_history_class_students
from app.services.attendance_service import (create_attendance,get_monthly_attendance)
from app.services.mark_service import get_marks,create_marks,get_class_exam_results
from app.services.announcement_service import get_announcements,create_announcement
from app.services.fee_service import get_fee,update_fee_payment
from app.services.teacher_history_service import (get_teacher_history)

app = FastAPI()


@app.get("/")
def health():
    return {"message": "School Teacher Portal API"}


@app.get("/profile", response_model=ProfileResponse)
def profile(
    role: UserRole,
    employee_id: str = None,
    student_id: int = None,
    parent_id: int = None,
    db: Session = Depends(get_db)
):
    if role == UserRole.Teacher:
        if employee_id is None:
            raise HTTPException(
                status_code=400,
                detail="employee_id is required for Teacher"
            )

        result = get_profile(
            db=db,
            role=role,
            id=employee_id
        )

    elif role == UserRole.Student:
        if student_id is None:
            raise HTTPException(
                status_code=400,
                detail="student_id is required for Student"
            )

        result = get_profile(
            db=db,
            role=role,
            id=student_id
        )

    elif role == UserRole.Parent:
        if parent_id is None:
            raise HTTPException(
                status_code=400,
                detail="parent_id is required for Parent"
            )

        result = get_profile(
            db=db,
            role=role,
            id=parent_id 
        )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"{role} not found"
        )

    return result

@app.get("/teacher-history",response_model=TeacherHistoryResponse)
def teacher_history(employee_id: str,academic_year: int,db: Session = Depends(get_db)):
    result = get_teacher_history(db=db,employee_id=employee_id,academic_year=academic_year)
    if result is None:
        raise HTTPException(status_code=404,detail=f"No service history found for {academic_year}")
    return result


@app.get("/my-class/students",response_model=list[MyClassStudentResponse])
def my_class_students(grade: int,section: str,db: Session = Depends(get_db)):
    return get_my_class_students(db=db,grade=grade,section=section)

@app.get("/teacher-history/students",response_model=list[MyClassStudentResponse])
def teacher_history_students(employee_id: str,academic_year: int,page: int,limit: int,db: Session = Depends(get_db)):
    if page < 1:
        raise HTTPException(status_code=400,detail="Page must be greater than 0")
    if limit < 1:
        raise HTTPException(status_code=400,detail="Limit must be greater than 0")

    result = get_history_class_students(db=db,employee_id=employee_id,academic_year=academic_year,page=page,limit=limit)

    if result is None:
        raise HTTPException(status_code=404,detail=f"No service history found for {academic_year}")
    return result
    

@app.get("/attendance",response_model=MonthlyAttendanceResponse)
def monthly_attendance(student_id: int,month: int,year: int,db: Session = Depends(get_db)):
    return get_monthly_attendance(db=db,student_id=student_id,month=month,year=year)

@app.post("/attendance",response_model=AttendanceCreateResponse)
def add_attendance(attendance_data: AttendanceCreate,db: Session = Depends(get_db)):
    return create_attendance(db,attendance_data)


@app.get("/marks/class-results",response_model=Union[ClassExamResultsResponse,OverallAcademicResponse])
def class_exam_results(grade: int,section: str,exam_id: int=None,page: int=1,limit: int=10,sort_by: SortBy=SortBy.rank,db: Session = Depends(get_db)):
    if page < 1:
        raise HTTPException(status_code=400,detail="Page must be greater than 0")
    if limit < 1:
        raise HTTPException(status_code=400,detail="Limit must be greater than 0")
    return get_class_exam_results(db=db,grade=grade,section=section,exam_id=exam_id,page=page,limit=limit,sort_by=sort_by)

    

@app.get("/my-class/marks",response_model=MarksResponse)
def marks(student_id: int,exam_id:int,db: Session = Depends(get_db)):
    return get_marks(db, student_id,exam_id)

@app.post("/my-class/Math-marks" ,response_model=MarksCreateResponse)
def add_marks(marks_data: MarksCreate,db: Session = Depends(get_db)):
    return create_marks(db=db,marks_data=marks_data)


@app.get("/my-class/announcements",response_model=list[AnnouncementResponse])
def announcements(db: Session = Depends(get_db)):
    return get_announcements(db)

@app.post("/announcements",response_model=AnnouncementCreateResponse,status_code=201)
def add_announcement(created_at: AnnouncementCreate,db: Session = Depends(get_db)):
    return create_announcement(db=db,created_at=created_at)

@app.get("/my-class/fees",response_model=FeeResponse)
def fees(student_id: int=None,db: Session = Depends(get_db)):
    return get_fee(db, student_id)

@app.put("/fees/payment",response_model=FeeResponse)
def update_payment(student_id: int,payment_data: FeePaymentUpdate,db: Session = Depends(get_db)):
    return update_fee_payment(db=db,student_id=student_id,payment_data=payment_data)

