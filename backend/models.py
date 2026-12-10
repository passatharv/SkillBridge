from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Enum
)
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(
        Enum("ADMIN", "STUDENT", name="user_roles"),
        nullable=False,
        default="STUDENT"
    )
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    student = relationship(
        "Student",
        back_populates="user",
        uselist=False
    )


class Course(Base):
    __tablename__ = "courses"

    course_id = Column(Integer, primary_key=True, index=True)
    course_name = Column(String(100), nullable=False)
    course_code = Column(String(20), unique=True, nullable=False)
    course_duration = Column(Integer, nullable=False)

    students = relationship("Student", back_populates="course")


class Student(Base):
    __tablename__ = "students"

    student_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    phone = Column(String(15), nullable=True)
    enrollment_date = Column(Date, nullable=False)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="RESTRICT"),
        unique=True,
        nullable=False
    )

    course_id = Column(
        Integer,
        ForeignKey("courses.course_id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    user = relationship("User", back_populates="student")
    course = relationship("Course", back_populates="students")