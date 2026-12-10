const API = "http://127.0.0.1:8000/api/v1";

let token = sessionStorage.getItem("token");
let currentUser = null;
let courses = [];
let students = [];

// -------------------- API HELPER --------------------

async function apiRequest(endpoint, method = "GET", body = null) {
    const headers = {};

    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }

    if (body !== null) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(`${API}${endpoint}`, {
        method,
        headers,
        ...(body !== null ? { body: JSON.stringify(body) } : {})
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.detail || "Something went wrong");
    }

    return data;
}

function showError(message) {
    alert(message);
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

// -------------------- PAGE CONTROL --------------------

function showPage(pageId) {
    document.querySelectorAll(
        "#loginPage, #adminDashboard, #studentDashboard"
    ).forEach(page => page.classList.add("hidden"));

    document.getElementById(pageId).classList.remove("hidden");
}

function showAdminSection(section) {
    document.querySelectorAll(".content-section").forEach(item => {
        item.classList.add("hidden");
    });

    document.getElementById(section + "Section").classList.remove("hidden");

    document.querySelectorAll("#adminDashboard .nav-btn").forEach(btn => {
        btn.classList.toggle("active", btn.dataset.section === section);
    });

    if (section === "overview") loadDashboard();
    if (section === "courses") loadCourses();
    if (section === "students") loadStudents();
}

// -------------------- LOGIN --------------------

document.getElementById("loginForm").addEventListener("submit", async event => {
    event.preventDefault();

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const errorElement = document.getElementById("loginError");

    errorElement.textContent = "";

    try {
        const response = await fetch(`${API}/auth/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Login failed");
        }

        token = data.access_token;
        sessionStorage.setItem("token", token);

        try {
            await apiRequest("/students/");

            currentUser = "ADMIN";
            showPage("adminDashboard");
            showAdminSection("overview");

        } catch (error) {
            if (error.message === "Admin access required") {
                currentUser = "STUDENT";
                showPage("studentDashboard");
                await loadStudentProfile();
            } else {
                throw error;
            }
        }

    } catch (error) {
        sessionStorage.removeItem("token");
        token = null;
        currentUser = null;
        errorElement.textContent = error.message;
    }
});

// -------------------- ADMIN DASHBOARD --------------------

async function loadDashboard() {
    try {
        const [studentData, courseData] = await Promise.all([
            apiRequest("/students/"),
            apiRequest("/courses/")
        ]);

        students = studentData;
        courses = courseData;

        document.getElementById("totalStudents").textContent =
            students.length;

        document.getElementById("totalCourses").textContent =
            courses.length;

    } catch (error) {
        showError(error.message);
    }
}

// -------------------- COURSE MANAGEMENT --------------------

async function loadCourses() {
    try {
        courses = await apiRequest("/courses/");

        const table = document.getElementById("coursesTable");
        table.innerHTML = "";

        if (courses.length === 0) {
            table.innerHTML =
                `<tr><td colspan="5">No courses found.</td></tr>`;
            return;
        }

        courses.forEach(course => {
            table.innerHTML += `
                <tr>
                    <td>${course.course_id}</td>
                    <td>${escapeHTML(course.course_name)}</td>
                    <td>${escapeHTML(course.course_code)}</td>
                    <td>${course.course_duration}</td>
                    <td>
                        <button class="secondary-btn"
                            onclick="editCourse(${course.course_id})">
                            Edit
                        </button>

                        <button class="delete-btn"
                            onclick="deleteCourse(${course.course_id})">
                            Delete
                        </button>
                    </td>
                </tr>
            `;
        });

    } catch (error) {
        showError(error.message);
    }
}

document.getElementById("addCourseBtn").addEventListener("click", () => {
    document.getElementById("courseForm").reset();
    document.getElementById("courseId").value = "";

    document.getElementById("courseFormTitle").textContent =
        "Add New Course";

    document.getElementById("courseFormPanel").classList.remove("hidden");
});

document.getElementById("cancelCourseBtn").addEventListener("click", () => {
    document.getElementById("courseFormPanel").classList.add("hidden");
});

function editCourse(id) {
    const course = courses.find(item => item.course_id === id);
    if (!course) return;

    document.getElementById("courseId").value = course.course_id;
    document.getElementById("courseName").value = course.course_name;
    document.getElementById("courseCode").value = course.course_code;
    document.getElementById("courseDuration").value =
        course.course_duration;

    document.getElementById("courseFormTitle").textContent =
        "Update Course";

    document.getElementById("courseFormPanel").classList.remove("hidden");
}

document.getElementById("courseForm").addEventListener("submit", async event => {
    event.preventDefault();

    const id = document.getElementById("courseId").value;

    const body = {
        course_name: document.getElementById("courseName").value.trim(),
        course_code: document.getElementById("courseCode").value.trim(),
        course_duration: Number(
            document.getElementById("courseDuration").value
        )
    };

    if (!body.course_name || !body.course_code ||
        !Number.isInteger(body.course_duration) ||
        body.course_duration <= 0) {
        showError("Please enter valid course details.");
        return;
    }

    try {
        if (id) {
            await apiRequest(`/courses/${id}`, "PATCH", body);
            alert("Course updated successfully!");
        } else {
            await apiRequest("/courses/", "POST", body);
            alert("Course created successfully!");
        }

        document.getElementById("courseFormPanel").classList.add("hidden");

        await loadCourses();
        await loadDashboard();

    } catch (error) {
        showError(error.message);
    }
});

async function deleteCourse(id) {
    if (!confirm("Are you sure you want to delete this course?")) return;

    try {
        await apiRequest(`/courses/${id}`, "DELETE");

        alert("Course deleted successfully!");

        await loadCourses();
        await loadDashboard();

    } catch (error) {
        showError(error.message);
    }
}

// -------------------- STUDENT MANAGEMENT --------------------

async function loadStudents() {
    try {
        const [studentData, courseData] = await Promise.all([
            apiRequest("/students/"),
            apiRequest("/courses/")
        ]);

        students = studentData;
        courses = courseData;

        const table = document.getElementById("studentsTable");
        table.innerHTML = "";

        if (students.length === 0) {
            table.innerHTML =
                `<tr><td colspan="6">No students found.</td></tr>`;
            return;
        }

        students.forEach(student => {
            table.innerHTML += `
                <tr>
                    <td>${student.student_id}</td>
                    <td>${escapeHTML(student.full_name)}</td>
                    <td>${escapeHTML(student.phone || "-")}</td>
                    <td>${escapeHTML(student.course.course_name)}</td>
                    <td>${student.enrollment_date}</td>
                    <td>
                        <button class="secondary-btn"
                            onclick="editStudent(${student.student_id})">
                            Edit
                        </button>

                        <button class="delete-btn"
                            onclick="deleteStudent(${student.student_id})">
                            Delete
                        </button>
                    </td>
                </tr>
            `;
        });

    } catch (error) {
        showError(error.message);
    }
}

// Populate course dropdown

function populateCourseDropdown(selectedCourseId = "") {
    const select = document.getElementById("studentCourse");

    select.innerHTML = `<option value="">Select a course</option>`;

    courses.forEach(course => {
        const option = document.createElement("option");

        option.value = course.course_id;
        option.textContent =
            `${course.course_name} (${course.course_code})`;

        select.appendChild(option);
    });

    select.value = selectedCourseId
        ? String(selectedCourseId)
        : "";
}

// ADD STUDENT

document.getElementById("addStudentBtn").addEventListener("click", async () => {
    try {
        courses = await apiRequest("/courses/");

        document.getElementById("studentForm").reset();

        populateCourseDropdown();

        const form = document.getElementById("studentForm");
        delete form.dataset.editId;

        document.getElementById("studentEmail").disabled = false;
        document.getElementById("studentPassword").disabled = false;
        document.getElementById("studentPassword").required = true;

        document.getElementById("studentFormTitle").textContent =
            "Register Student";

        document.getElementById("studentFormPanel").classList.remove("hidden");

    } catch (error) {
        showError(error.message);
    }
});

// CANCEL STUDENT FORM

document.getElementById("cancelStudentBtn").addEventListener("click", () => {
    document.getElementById("studentFormPanel").classList.add("hidden");

    const form = document.getElementById("studentForm");
    delete form.dataset.editId;
});

// EDIT STUDENT

async function editStudent(id) {
    const student = students.find(item => item.student_id === id);
    if (!student) return;

    try {
        // Fetch courses before setting the selected course.
        courses = await apiRequest("/courses/");

        document.getElementById("studentForm").reset();

        // Populate dropdown with all available courses.
        populateCourseDropdown(student.course_id);

        document.getElementById("studentName").value =
            student.full_name;

        document.getElementById("studentPhone").value =
            student.phone || "";

        // Keep account credentials unchanged during editing.
        document.getElementById("studentEmail").disabled = true;
        document.getElementById("studentPassword").disabled = true;
        document.getElementById("studentPassword").required = false;

        document.getElementById("studentFormTitle").textContent =
            "Update Student";

        document.getElementById("studentForm").dataset.editId = id;

        document.getElementById("studentFormPanel").classList.remove("hidden");

    } catch (error) {
        showError(error.message);
    }
}

// SAVE STUDENT

document.getElementById("studentForm").addEventListener("submit", async event => {
    event.preventDefault();

    const form = document.getElementById("studentForm");
    const editId = form.dataset.editId;

    const courseId = document.getElementById("studentCourse").value;

    if (!courseId) {
        showError("Please select a course.");
        return;
    }

    try {
        if (editId) {
            const body = {
                full_name: document.getElementById("studentName").value.trim(),
                phone: document.getElementById("studentPhone").value.trim() || null,
                course_id: Number(courseId)
            };

            if (!body.full_name) {
                showError("Please enter the student's name.");
                return;
            }

            await apiRequest(`/students/${editId}`, "PATCH", body);

            delete form.dataset.editId;

            alert("Student updated successfully!");

        } else {
            const body = {
                full_name: document.getElementById("studentName").value.trim(),
                email: document.getElementById("studentEmail").value.trim(),
                password: document.getElementById("studentPassword").value,
                phone: document.getElementById("studentPhone").value.trim() || null,
                enrollment_date: document.getElementById("enrollmentDate").value,
                course_id: Number(courseId)
            };

            if (!body.full_name || !body.email ||
                !body.password || !body.enrollment_date) {
                showError("Please fill in all required student details.");
                return;
            }

            await apiRequest("/students/", "POST", body);

            alert("Student registered successfully!");
        }

        document.getElementById("studentFormPanel").classList.add("hidden");

        await loadStudents();
        await loadDashboard();

    } catch (error) {
        showError(error.message);
    }
});

// DELETE STUDENT

async function deleteStudent(id) {
    if (!confirm("Are you sure you want to delete this student?")) return;

    try {
        await apiRequest(`/students/${id}`, "DELETE");

        alert("Student deleted successfully!");

        await loadStudents();
        await loadDashboard();

    } catch (error) {
        showError(error.message);
    }
}

// -------------------- STUDENT PROFILE --------------------

async function loadStudentProfile() {
    try {
        const student = await apiRequest("/students/me");

        document.getElementById("profileName").textContent =
            student.full_name;

        document.getElementById("profileId").textContent =
            student.student_id;

        document.getElementById("profilePhone").textContent =
            student.phone || "-";

        document.getElementById("profileDate").textContent =
            student.enrollment_date;

        document.getElementById("profileCourse").textContent =
            student.course.course_name;

        document.getElementById("profileCourseCode").textContent =
            student.course.course_code;

        document.getElementById("profileDuration").textContent =
            student.course.course_duration;

    } catch (error) {
        showError(error.message);
        logout();
    }
}

// -------------------- NAVIGATION --------------------

document.querySelectorAll("#adminDashboard .nav-btn").forEach(button => {
    button.addEventListener("click", () => {
        showAdminSection(button.dataset.section);
    });
});

// -------------------- LOGOUT --------------------

function logout() {
    token = null;
    currentUser = null;

    sessionStorage.removeItem("token");

    document.getElementById("loginForm").reset();
    document.getElementById("loginError").textContent = "";

    showPage("loginPage");
}

document.getElementById("adminLogout").addEventListener("click", logout);
document.getElementById("studentLogout").addEventListener("click", logout);

// -------------------- INITIAL SESSION CHECK --------------------

async function restoreSession() {
    if (!token) {
        showPage("loginPage");
        return;
    }

    try {
        await apiRequest("/students/");

        currentUser = "ADMIN";

        showPage("adminDashboard");
        showAdminSection("overview");

    } catch (error) {
        if (error.message === "Admin access required") {
            currentUser = "STUDENT";

            showPage("studentDashboard");
            await loadStudentProfile();

        } else {
            logout();
        }
    }
}

restoreSession();