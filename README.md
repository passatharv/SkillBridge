SkillBridge – Student and Course Management System

A full-stack Student and Course Management System developed as part of the Sciqus Backend Development Task. The application provides REST APIs to manage students and courses, with secure authentication and role-based access control.

1. Project Overview

SkillBridge is designed to simplify student registration, course management, and enrollment tracking.

The system supports two types of users:

- Admin: Can create, view, update, and delete student and course records.
- Student: Can log in and view their own profile and enrolled course information.

2. Features

Authentication and Authorization

- JWT-based user authentication.
- Secure password hashing using Argon2.
- Role-based access control (Admin and Student).
- Protected API endpoints.

Course Management

- Add new courses.
- View all available courses.
- Update course information.
- Delete courses.
- Unique course code validation.

Student Management

- Register new students.
- Assign students to courses.
- View student details with course information.
- Retrieve students enrolled in a particular course.
- Update student details and course assignments.
- Delete student records.

Student Portal

- Student login.
- View personal profile.
- View enrolled course information.
- Restricted access to administrative operations.

Database Management

- MySQL relational database.
- SQLAlchemy ORM.
- Primary key and foreign key relationships.
- Database constraints and validations.
- Transaction handling with rollback on errors.

3. Technology Stack

Component| Technology
Backend| Python, FastAPI
Database| MySQL 8
ORM| SQLAlchemy
Authentication| JWT
Password Hashing| Argon2
Frontend| HTML, CSS, JavaScript
API Documentation| Swagger UI
Database Driver| PyMySQL

4. Project Structure

SkillBridge/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── auth.py
│   ├── students.py
│   ├── courses.py
│   ├── create_admin.py
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── database/
│   └── schema.sql
│
├── screenshots/
│
├── README.md
└── .gitignore

5. Database Design

The application uses three main tables.

Users

Stores authentication and user role information.

Column| Description
user_id| Primary key
email| Unique user email
password_hash| Hashed password
role| ADMIN or STUDENT
is_active| Account status
created_at| Account creation timestamp

Courses

Stores available course information.

Column| Description
course_id| Primary key
course_name| Name of the course
course_code| Unique course code
course_duration| Course duration

Students

Stores student profile and enrollment information.

Column| Description
student_id| Primary key
full_name| Student name
phone| Contact number
enrollment_date| Enrollment date
user_id| Foreign key referencing Users
course_id| Foreign key referencing Courses

Database Relationships

- One User account is associated with one Student profile.
- One Course can have multiple Students.
- Each Student is assigned to one Course.
- Foreign key constraints maintain referential integrity.
- Course deletion is restricted when students are enrolled.

6. Installation and Setup

Prerequisites

Install the following:

- Python 3.10 or higher
- MySQL 8
- Visual Studio Code
- VS Code Live Server extension

Step 1: Clone the Repository

git clone YOUR_GITHUB_REPOSITORY_URL
cd SkillBridge

Step 2: Create MySQL Database

Open MySQL and execute:

CREATE DATABASE skillbridge;

The application creates the required tables automatically when the backend starts.

Alternatively, the database schema is available in:

"database/schema.sql"

Step 3: Configure Environment Variables

Inside the "backend" folder, create a ".env" file.

DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=skillbridge

JWT_SECRET_KEY=your_secret_key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

Replace the placeholder values with your local configuration.

Step 4: Create Virtual Environment

Open a terminal inside the backend directory:

cd backend

python -m venv venv

Activate the environment on Windows:

.\venv\Scripts\Activate.ps1

Step 5: Install Dependencies

pip install -r requirements.txt

Step 6: Create Admin Account

Run:

python create_admin.py

Enter your admin email and password when prompted.

Step 7: Start the Backend Server

uvicorn main:app --reload

Backend URL:

"http://127.0.0.1:8000"

Swagger API Documentation:

"http://127.0.0.1:8000/docs"

Step 8: Run the Frontend

1. Open the "frontend" folder in VS Code.
2. Right-click "index.html".
3. Select Open with Live Server.

Frontend URL:

"http://127.0.0.1:5500"

Keep MySQL, FastAPI, and Live Server running while using the application.

7. API Endpoints

Base URL:

"http://127.0.0.1:8000/api/v1"

Authentication

Method| Endpoint| Description
POST| /auth/login| User login

Courses

Method| Endpoint| Description
POST| /courses/| Create course
GET| /courses/| Get all courses
GET| /courses/{course_id}| Get course by ID
PATCH| /courses/{course_id}| Update course
DELETE| /courses/{course_id}| Delete course

Students

Method| Endpoint| Description
POST| /students/| Register student
GET| /students/| Get all students
GET| /students/me| Get logged-in student's profile
GET| /students/course/{course_id}| Get students by course
GET| /students/{student_id}| Get student by ID
PATCH| /students/{student_id}| Update student
DELETE| /students/{student_id}| Delete student

Protected endpoints require a valid JWT bearer token and the appropriate user role.

8. Security and Validation

- Passwords are stored using Argon2 hashing.
- JWT tokens are used for authentication.
- Admin-only operations are protected through role-based authorization.
- Students can only access their own profile and course information.
- Course existence is validated before student registration or course reassignment.
- Duplicate email addresses and course codes are restricted.
- Database transactions are rolled back when write operations fail.

9. Future Enhancements

- Forgot password and password recovery.
- Email verification.
- Student profile editing.
- Pagination and advanced search.
- Deployment to a cloud hosting platform.

10. Author

Developed as part of the Sciqus Backend Development Task – Student and Course Management.

Project Name: SkillBridge – Student and Course Management System

