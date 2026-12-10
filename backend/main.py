from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
import models

from auth import router as auth_router
from courses import router as courses_router
from students import router as students_router


# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="SkillBridge API",
    description="Student and Course Management System",
    version="1.0.0"
)


# Allow React frontend to access backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(auth_router, prefix="/api/v1")
app.include_router(courses_router, prefix="/api/v1")
app.include_router(students_router, prefix="/api/v1")


@app.get("/")
def home():
    return {
        "message": "Welcome to SkillBridge API",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}