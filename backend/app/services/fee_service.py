from sqlalchemy.orm import Session
from app.logger import logger
from app.database.models import Student, Fee
from app.schemas.schemas import FeeResponse,FeePaymentUpdate
def get_fee(db: Session, student_id: int):

    student = (db.query(Student).filter(Student.student_id == student_id).first())
    if student is None:
        return None
    fee = (db.query(Fee).filter(Fee.student_id == student_id).first())
    if fee is None:
        return None
    return FeeResponse(
        student_id=student.student_id,
        student_name=student.full_name,
        total_fee=fee.total_fee,
        paid_amount=fee.paid_amount,
        due_amount=fee.due_amount,
        status=fee.status
    )

def update_fee_payment(
    db: Session,
    student_id: int,
    payment_data: FeePaymentUpdate
):
    student = db.query(Student).filter(
        Student.student_id == student_id
    ).first()

    if student is None:
        logger.warning("Student not found: student_id=%s",student_id)
        return None

    fee = db.query(Fee).filter(
        Fee.student_id == student_id
    ).first()

    if fee is None:
        return None

    updated_paid_amount = (
        fee.paid_amount + payment_data.payment_amount
    )

    if updated_paid_amount > fee.total_fee:
        return "EXCESS_PAYMENT"

    fee.paid_amount = updated_paid_amount
    fee.due_amount = fee.total_fee - updated_paid_amount

    if fee.due_amount == 0:
        fee.status = "Paid"
    else:
        fee.status = "Pending"

    try:
        db.commit()
        db.refresh(fee)

    except Exception:
        db.rollback()
        raise

    return FeeResponse(
        student_id=student.student_id,
        student_name=student.full_name,
        total_fee=fee.total_fee,
        paid_amount=fee.paid_amount,
        due_amount=fee.due_amount,
        status=fee.status
    )
