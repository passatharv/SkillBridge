from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from database import get_db
from models import Student, User, Course
from schemas import StudentCreate, StudentUpdate, StudentResponse
from auth import require_admin, get_current_user, hash_password

router = APIRouter(prefix="/students", tags=["Students"])


# Register a student - Admin only
@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    try:
        existing_user = db.query(User).filter(
            User.email == student_data.email
        ).first()

        if existing_user:
            raise HTTPException(status_code=409, detail="Email already registered")

        course = db.query(Course).filter(
            Course.course_id == student_data.course_id
        ).first()

        if not course:
            raise HTTPException(status_code=404, detail="Course not found")

        user = User(
            email=student_data.email,
            password_hash=hash_password(student_data.password),
            role="STUDENT"
        )

        db.add(user)
        db.flush()

        student = Student(
            full_name=student_data.full_name,
            phone=student_data.phone,
            enrollment_date=student_data.enrollment_date,
            user_id=user.user_id,
            course_id=student_data.course_id
        )

        db.add(student)
        db.commit()

        return (
            db.query(Student)
            .options(joinedload(Student.course))
            .filter(Student.student_id == student.student_id)
            .first()
        )

    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Student registration failed")


# Get all students - Admin only
@router.get("/", response_model=list[StudentResponse])
def get_all_students(
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    return (
        db.query(Student)
        .options(joinedload(Student.course))
        .order_by(Student.student_id)
        .all()
    )


# Get logged-in student's own details
@router.get("/me", response_model=StudentResponse)
def get_my_details(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    if current_user.role != "STUDENT":
        raise HTTPException(status_code=403, detail="Student access only")

    student = (
        db.query(Student)
        .options(joinedload(Student.course))
        .filter(Student.user_id == current_user.user_id)
        .first()
    )

    if not student:
        raise HTTPException(status_code=404, detail="Student record not found")

    return student


# Get students by course - Admin only
@router.get("/course/{course_id}", response_model=list[StudentResponse])
def get_students_by_course(
    course_id: int,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    course = db.query(Course).filter(
        Course.course_id == course_id
    ).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    return (
        db.query(Student)
        .options(joinedload(Student.course))
        .filter(Student.course_id == course_id)
        .all()
    )


# Get student by ID - Admin only
@router.get("/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    student = (
        db.query(Student)
        .options(joinedload(Student.course))
        .filter(Student.student_id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return student


# Update student - Admin only
@router.patch("/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    student_data: StudentUpdate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    student = db.query(Student).filter(
        Student.student_id == student_id
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    updates = student_data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(status_code=400, detail="No update data provided")

    if updates.get("course_id") is not None:
        course = db.query(Course).filter(
            Course.course_id == updates["course_id"]
        ).first()

        if not course:
            raise HTTPException(status_code=404, detail="Course not found")

    try:
        for key, value in updates.items():
            setattr(student, key, value)

        db.commit()

        return (
            db.query(Student)
            .options(joinedload(Student.course))
            .filter(Student.student_id == student_id)
            .first()
        )

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Student update failed")


# Delete student - Admin only
@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    student = db.query(Student).filter(
        Student.student_id == student_id
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    try:
        user = db.query(User).filter(
            User.user_id == student.user_id
        ).first()

        db.delete(student)

        if user:
            db.delete(user)

        db.commit()

        return {"message": "Student deleted successfully"}

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Student deletion failed")