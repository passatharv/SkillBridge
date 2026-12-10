from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import Course, Student
from schemas import CourseCreate, CourseUpdate, CourseResponse
from auth import require_admin, get_current_user

router = APIRouter(prefix="/courses", tags=["Courses"])


# Create course - Admin only
@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def create_course(
    course_data: CourseCreate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    existing = db.query(Course).filter(
        Course.course_code == course_data.course_code
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Course code already exists"
        )

    course = Course(**course_data.model_dump())

    try:
        db.add(course)
        db.commit()
        db.refresh(course)
        return course

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Course creation failed"
        )


# Get all courses - Logged-in users
@router.get("/", response_model=list[CourseResponse])
def get_courses(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return db.query(Course).order_by(Course.course_id).all()


# Get course by ID - Logged-in users
@router.get("/{course_id}", response_model=CourseResponse)
def get_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    course = db.query(Course).filter(
        Course.course_id == course_id
    ).first()

    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    return course


# Update course - Admin only
@router.patch("/{course_id}", response_model=CourseResponse)
def update_course(
    course_id: int,
    course_data: CourseUpdate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    course = db.query(Course).filter(
        Course.course_id == course_id
    ).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    updates = course_data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No update data provided"
        )

    if "course_code" in updates:
        duplicate = db.query(Course).filter(
            Course.course_code == updates["course_code"],
            Course.course_id != course_id
        ).first()

        if duplicate:
            raise HTTPException(
                status_code=409,
                detail="Course code already exists"
            )

    try:
        for key, value in updates.items():
            setattr(course, key, value)

        db.commit()
        db.refresh(course)

        return course

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Course update failed"
        )


# Delete course - Admin only
@router.delete("/{course_id}")
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    course = db.query(Course).filter(
        Course.course_id == course_id
    ).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    enrolled_student = db.query(Student).filter(
        Student.course_id == course_id
    ).first()

    if enrolled_student:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete course because students are enrolled"
        )

    try:
        db.delete(course)
        db.commit()

        return {"message": "Course deleted successfully"}

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Course deletion failed"
        )