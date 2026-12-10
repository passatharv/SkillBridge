from datetime import date, datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ---------- COURSE SCHEMAS ----------

class CourseCreate(BaseModel):
    course_name: str = Field(min_length=2, max_length=100)
    course_code: str = Field(min_length=2, max_length=20)
    course_duration: int = Field(gt=0)


class CourseUpdate(BaseModel):
    course_name: str | None = Field(default=None, min_length=2, max_length=100)
    course_code: str | None = Field(default=None, min_length=2, max_length=20)
    course_duration: int | None = Field(default=None, gt=0)


class CourseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    course_id: int
    course_name: str
    course_code: str
    course_duration: int


# ---------- STUDENT SCHEMAS ----------

class StudentCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)
    phone: str | None = Field(default=None, max_length=15)
    enrollment_date: date
    course_id: int = Field(gt=0)


class StudentUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=100)
    phone: str | None = Field(default=None, max_length=15)
    course_id: int | None = Field(default=None, gt=0)


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    student_id: int
    full_name: str
    phone: str | None
    enrollment_date: date
    user_id: int
    course_id: int
    course: CourseResponse


# ---------- AUTHENTICATION SCHEMAS ----------

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    email: EmailStr
    role: str