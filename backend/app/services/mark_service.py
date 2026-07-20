from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.logger import logger

from app.database.models import (Student,Subject,ClassRoom,Exam,Marks)

from app.schemas.schemas import (MarksResponse,MarkDetail, MarksCreate,MarksCreateResponse,StudentExamResult,SubjectMark,ClassExamResultsResponse,SortBy,OverallStudentResult,
    OverallAcademicResponse,)

def get_marks(db: Session,student_id: int,exam_id: int):
    logger.info("Fetching marks for student_id=%s and exam_id=%s",student_id,exam_id)
    student = (db.query(Student).filter(Student.student_id == student_id).first())
    if student is None:
        logger.warning("Student not found: student_id=%s",student_id)
        return None

    exam_exists = (db.query(Exam).filter(Exam.exam_id == exam_id).first())
    if exam_exists is None:
        return "EXAM_NOT_FOUND"
    records = (db.query(Marks, Subject, Exam).join(Subject,Marks.subject_id == Subject.subject_id).join(Exam,Marks.exam_id == Exam.exam_id)
        .filter(Marks.student_id == student_id,Marks.exam_id == exam_id).all())
    report = []
    for mark, subject, exam in records:
        report.append(MarkDetail(
                subject=subject.subject_name,
                exam=exam.exam_name,
                maximum_marks=mark.maximum_marks,
                obtained_marks=mark.obtained_marks,
                grade=mark.grade,
            )

        )

    return MarksResponse(
        student_id=student.student_id,
        student_name=student.full_name,
        marks=report
    )


def create_marks(
    db: Session,
    marks_data: MarksCreate
):

    classroom = (
        db.query(ClassRoom)
        .filter(
            ClassRoom.grade == marks_data.grade,
            ClassRoom.section == marks_data.section.upper()
        )
        .first()
    )

    if classroom is None:
        return "CLASS_NOT_FOUND"

    subject = (
        db.query(Subject)
        .filter(
            Subject.subject_id == marks_data.subject_id
        )
        .first()
    )

    if subject is None:
        return "SUBJECT_NOT_FOUND"

    exam = (
        db.query(Exam)
        .filter(
            Exam.exam_id == marks_data.exam_id
        )
        .first()
    )

    if exam is None:
        return "EXAM_NOT_FOUND"

    mark_records = []

    for student_mark in marks_data.marks:

        student = (
            db.query(Student)
            .filter(
                Student.student_id ==
                student_mark.student_id,
                Student.class_room_id ==
                classroom.class_room_id
            )
            .first()
        )

        if student is None:
            return "STUDENT_NOT_IN_CLASS"

        if (
            student_mark.obtained_marks
            > marks_data.maximum_marks
        ):
            return "INVALID_MARKS"

        existing_mark = (
            db.query(Marks)
            .filter(
                Marks.student_id ==
                student_mark.student_id,
                Marks.subject_id ==
                marks_data.subject_id,
                Marks.exam_id ==
                marks_data.exam_id
            )
            .first()
        )

        if existing_mark is not None:
            return "MARKS_ALREADY_EXIST"

        new_mark = Marks(
            student_id=student_mark.student_id,
            # class_room_id=classroom.class_room_id,
            subject_id=marks_data.subject_id,
            exam_id=marks_data.exam_id,
            maximum_marks=marks_data.maximum_marks,
            obtained_marks=
            student_mark.obtained_marks
        )

        mark_records.append(new_mark)

    try:

        db.add_all(mark_records)

        db.commit()

    except Exception:

        db.rollback()

        raise

    return MarksCreateResponse(
        message="Marks saved successfully",
        grade=classroom.grade,
        section=classroom.section,
        subject=subject.subject_name,
        exam=exam.exam_name,
        total_students=len(mark_records)
    )



def get_class_exam_results(
    db: Session,
    grade: int,
    section: str,
    exam_id: int | None,
    page: int,
    limit: int,
    sort_by: SortBy
):

    classroom = (
        db.query(ClassRoom)
        .filter(
            ClassRoom.grade == grade,
            ClassRoom.section == section
        )
        .first()
    )

    if not classroom:
        raise HTTPException(
            status_code=404,
            detail="Classroom not found"
        )
    

    if exam_id is None:

        students = (
            db.query(Student)
            .filter(
                Student.class_room_id == classroom.class_room_id
            )
            .order_by(Student.roll_number)
            .all()
        )

        ranked_results = []

        for student in students:

            exam_summary = (
                db.query(
                    Marks.exam_id,
                    func.sum(Marks.obtained_marks).label("obtained"),
                    func.sum(Marks.maximum_marks).label("maximum")
                )
                .filter(
                    Marks.student_id == student.student_id
                )
                .group_by(Marks.exam_id)
                .all()
            )

            ut1 = 0
            ut2 = 0
            mid = 0
            final = 0

            for row in exam_summary:

                percentage = round(
                    (row.obtained / row.maximum) * 100,
                    2
                )

                if row.exam_id == 1:
                    ut1 = percentage

                elif row.exam_id == 2:
                    ut2 = percentage

                elif row.exam_id == 3:
                    mid = percentage

                elif row.exam_id == 4:
                    final = percentage

            overall = round(
                (ut1 + ut2 + mid + final) / 4,
                2
            )

            if overall >= 90:
                grade_name = "A+"
                performance = "Outstanding"

            elif overall >= 80:
                grade_name = "A"
                performance = "Excellent"

            elif overall >= 70:
                grade_name = "B"
                performance = "Very Good"

            elif overall >= 60:
                grade_name = "C"
                performance = "Good"

            elif overall >= 50:
                grade_name = "D"
                performance = "Average"

            else:
                grade_name = "F"
                performance = "Needs Improvement"

            ranked_results.append(

                OverallStudentResult(

                    rank=0,

                    student_id=student.student_id,

                    roll_number=student.roll_number,

                    student_name=student.full_name,

                    unit_test_1_percentage=ut1,

                    unit_test_2_percentage=ut2,

                    mid_term_percentage=mid,

                    final_exam_percentage=final,

                    overall_percentage=overall,

                    overall_grade=grade_name,

                    academic_performance=performance
                )
            )
        ranked_results.sort(key=lambda x: x.overall_percentage,reverse=True) 



        ranked_results.sort(
        key=lambda x: x.overall_percentage,
        reverse=True
    )

        for rank, student in enumerate(
            ranked_results,
            start=1
        ):
            student.rank = rank

        if sort_by == SortBy.roll_number:

            ranked_results.sort(
                key=lambda x: x.roll_number
            )

        else:

            ranked_results.sort(
                key=lambda x: x.rank
            )

        total_students = len(ranked_results)

        total_pages = (
            total_students + limit - 1
        ) // limit

        start = (page - 1) * limit
        end = start + limit

        return OverallAcademicResponse(

            grade=classroom.grade,

            section=classroom.section,

            total_students=total_students,

            current_page=page,

            limit=limit,

            total_pages=total_pages,

            results=ranked_results[start:end]
        )

    exam = (
        db.query(Exam)
        .filter(Exam.exam_id == exam_id)
        .first()
    )

    if not exam:
        raise HTTPException(
            status_code=404,
            detail="Exam not found"
        )

    students = (
        db.query(Student)
        .filter(
            Student.class_room_id == classroom.class_room_id
        )
        .order_by(Student.roll_number)
        .all()
    )

    student_results = []

    for student in students:

        marks = (
            db.query(Marks, Subject)
            .join(
                Subject,
                Marks.subject_id == Subject.subject_id
            )
            .filter(
                Marks.student_id == student.student_id,
                Marks.exam_id == exam_id
            )
            .all()
        )

        subject_list = []

        total_obtained = 0
        total_maximum = 0

        for mark, subject in marks:

            subject_list.append(
                SubjectMark(
                    subject_name=subject.subject_name,
                    obtained_marks=mark.obtained_marks,
                    maximum_marks=mark.maximum_marks
                )
            )

            total_obtained += mark.obtained_marks
            total_maximum += mark.maximum_marks

        percentage = (
            round((total_obtained / total_maximum) * 100, 2)
            if total_maximum > 0
            else 0
        )

        student_results.append(
            {
                "student_id": student.student_id,
                "roll_number": student.roll_number,
                "student_name": student.full_name,
                "subjects": subject_list,
                "total_obtained_marks": total_obtained,
                "total_maximum_marks": total_maximum,
                "overall_percentage": percentage
            }
        )

    student_results.sort(
        key=lambda x: x["overall_percentage"],
        reverse=True
    )

    ranked_results = []

    for index, student in enumerate(student_results, start=1):

        ranked_results.append(
            StudentExamResult(
                rank=index,
                student_id=student["student_id"],
                roll_number=student["roll_number"],
                student_name=student["student_name"],
                subjects=student["subjects"],
                total_obtained_marks=student["total_obtained_marks"],
                total_maximum_marks=student["total_maximum_marks"],
                overall_percentage=student["overall_percentage"]
            )
        )

    if sort_by == SortBy.roll_number:
        ranked_results.sort(
            key=lambda x: x.roll_number
        )
    else:
        ranked_results.sort(
            key=lambda x: x.rank
        )

    total_students = len(ranked_results)
    total_pages = (total_students + limit - 1) // limit

    start = (page - 1) * limit
    end = start + limit

    return ClassExamResultsResponse(
        grade=classroom.grade,
        section=classroom.section,
        exam_id=exam.exam_id,
        total_students=total_students,
        current_page=page,
        limit=limit,
        total_pages=total_pages,
        results=ranked_results[start:end]
    )