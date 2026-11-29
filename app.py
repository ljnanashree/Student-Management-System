
import os
import sqlite3
import csv
import io
from datetime import date, datetime, timedelta
from functools import wraps

import psycopg
from psycopg.rows import dict_row

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, make_response, Response
)

from werkzeug.security import (
    generate_password_hash, check_password_hash
)

app = Flask(__name__)

# Use an environment variable for the secret key.
# The fallback is for local development only.
app.secret_key = os.environ.get(
    "SECRET_KEY", "development-only-change-this-secret"
)

app.config["DATABASE"] = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "students.db"
)


# DATABASE CONNECTION
class DatabaseConnection:
    def __init__(self, connection, is_postgres):
        self.connection = connection
        self.is_postgres = is_postgres

    def execute(self, query, params=()):
        if self.is_postgres:
            query = query.replace("?", "%s")

        return self.connection.execute(query, params)

    def __enter__(self):
        self.connection.__enter__()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return self.connection.__exit__(
            exc_type, exc_value, traceback
        )



def get_db():
    # SQLite is allowed only during automated tests.
    if app.config.get("TESTING"):
        connection = sqlite3.connect(app.config["DATABASE"])
        connection.row_factory = sqlite3.Row
        return DatabaseConnection(connection, False)

    # Production must always use PostgreSQL.
    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is missing. PostgreSQL connection required."
        )

    connection = psycopg.connect(
        database_url,
        row_factory=dict_row
    )

    return DatabaseConnection(connection, True)




# CREATE TABLES AND INITIAL ADMIN
def init_db():
    is_postgres = (
        bool(os.environ.get("DATABASE_URL"))
        and not app.config.get("TESTING")
    )

    if is_postgres:
        students_table = """
            CREATE TABLE IF NOT EXISTS students (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                roll TEXT NOT NULL UNIQUE,
                course TEXT NOT NULL
            )
        """

        admins_table = """
    CREATE TABLE IF NOT EXISTS admins (
        id SERIAL PRIMARY KEY,
        username TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'admin',
        student_id INTEGER REFERENCES students(id) ON DELETE SET NULL
            )
        """

        attendance_table = """
            CREATE TABLE IF NOT EXISTS attendance (
                id SERIAL PRIMARY KEY,
                student_id INTEGER NOT NULL
                    REFERENCES students(id) ON DELETE CASCADE,
                attendance_date DATE NOT NULL,
                status TEXT NOT NULL
                    CHECK (status IN ('Present', 'Absent')),
                UNIQUE (student_id, attendance_date)
            )
        """

        activity_logs_table = """
            CREATE TABLE IF NOT EXISTS activity_logs (
                id SERIAL PRIMARY KEY,
                username TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """

    else:
        students_table = """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll TEXT NOT NULL UNIQUE,
                course TEXT NOT NULL
            )
        """

        admins_table = """
    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'admin',
        student_id INTEGER REFERENCES students(id) ON DELETE SET NULL
    )
"""

        attendance_table = """
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL
                    REFERENCES students(id) ON DELETE CASCADE,
                attendance_date DATE NOT NULL,
                status TEXT NOT NULL
                    CHECK (status IN ('Present', 'Absent')),
                UNIQUE (student_id, attendance_date)
            )
        """

        activity_logs_table = """
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """

    with get_db() as db:
        db.execute(students_table)
        db.execute(admins_table)
        db.execute(attendance_table)
        db.execute(activity_logs_table)

                # MIGRATE EXISTING ADMINS TABLE
        if db.is_postgres:
            columns = db.execute("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'admins'
                AND table_schema = current_schema()
            """).fetchall()

            existing_columns = {
                column["column_name"] for column in columns
            }
        else:
            columns = db.execute(
                "PRAGMA table_info(admins)"
            ).fetchall()

            existing_columns = {
                column["name"] for column in columns
            }

        if "role" not in existing_columns:
            db.execute("""
                ALTER TABLE admins
                ADD COLUMN role TEXT NOT NULL DEFAULT 'admin'
            """)

        if "student_id" not in existing_columns:
            db.execute("""
                ALTER TABLE admins
                ADD COLUMN student_id INTEGER
                REFERENCES students(id) ON DELETE SET NULL
            """)
        if "is_active" not in existing_columns:
            db.execute("""
                ALTER TABLE admins
                ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1
            """)
        username = os.environ.get("ADMIN_USERNAME", "admin")
        password = os.environ.get("ADMIN_PASSWORD", "Admin@123")

        existing_admin = db.execute(
            "SELECT id FROM admins WHERE username = ?",
            (username,)
        ).fetchone()

        if existing_admin is None:
            db.execute("""
                INSERT INTO admins (username, password_hash)
                VALUES (?, ?)
            """, (username, generate_password_hash(password)))

# RECORD RECENT ACTIVITY
def log_activity(action, details, db=None):
    username = session.get("admin", "admin")
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if db is not None:
        db.execute("""
            INSERT INTO activity_logs
                (username, action, details, created_at)
            VALUES (?, ?, ?, ?)
        """, (username, action, details, created_at))
    else:
        with get_db() as connection:
            connection.execute("""
                INSERT INTO activity_logs
                    (username, action, details, created_at)
                VALUES (?, ?, ?, ?)
            """, (username, action, details, created_at))

# ROLE-BASED LOGIN PROTECTION
def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


# ROLE PERMISSION PROTECTION
def role_required(*allowed_roles):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))

            if session.get("role") not in allowed_roles:
                return "You do not have permission to access this page.", 403

            return view(*args, **kwargs)

        return wrapped_view
    return decorator




# ROLE-BASED LOGIN

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        if session.get("role") == "student":
            return redirect(url_for("student_dashboard"))
        return redirect(url_for("home"))

    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        selected_role = request.form.get("role", "")

        if selected_role not in ("admin", "teacher", "student"):
            error = "Please select a valid role."

        else:
            with get_db() as db:
                user = db.execute(
                    "SELECT * FROM admins WHERE username = ?",
                    (username,)
                ).fetchone()

            if not user or not check_password_hash(
                user["password_hash"], password
            ):
                error = "Invalid username or password."

            elif not user["is_active"]:
                error = "Your account has been deactivated. Please contact the administrator."

            elif user["role"] != selected_role:
                error = "The selected role does not match this account."

            else:
                session.clear()
                session["user_id"] = user["id"]
                session["admin"] = user["username"]
                session["role"] = user["role"]
                session["student_id"] = user["student_id"]

                if user["role"] == "student":
                    return redirect(url_for("student_dashboard"))

                return redirect(url_for("home"))

    return render_template("login.html", error=error)




# ADMIN LOGOUT
@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))


# HOME PAGE - VIEW AND SEARCH STUDENTS
@app.route("/")
@role_required("admin", "teacher")
def home():
    search = request.args.get("q", "").strip()

    with get_db() as db:
        students = db.execute("""
            SELECT * FROM students
            WHERE name LIKE ? OR roll LIKE ? OR course LIKE ?
            ORDER BY id DESC
        """, (f"%{search}%", f"%{search}%", f"%{search}%")).fetchall()

        total = db.execute(
    "SELECT COUNT(*) AS count FROM students"
).fetchone()["count"]

    return render_template(
        "index.html",
        students=students,
        total=total,
        search=search
    )


# ADD STUDENT
@app.route("/add", methods=["POST"])
@role_required("admin")
def add_student():
    name = request.form.get("name", "").strip()
    roll = request.form.get("roll", "").strip()
    course = request.form.get("course", "").strip()

    if not name or not roll or not course:
        return "All fields are required", 400

    try:
        with get_db() as db:
            db.execute("""
                INSERT INTO students (name, roll, course)
                VALUES (?, ?, ?)
            """, (name, roll, course))

        log_activity(
            "Student Added",
            f"Added {name} (Roll: {roll})"
    )

    except (sqlite3.IntegrityError, psycopg.IntegrityError):
     return "Roll number already exists", 409

    return redirect(url_for("home"))

# DELETE STUDENT
@app.route("/delete/<int:student_id>", methods=["POST"])
@role_required("admin")
def delete_student(student_id):
    with get_db() as db:
        student = db.execute(
            "SELECT name, roll FROM students WHERE id = ?",
            (student_id,)
        ).fetchone()

        if student is not None:
            db.execute(
                "DELETE FROM students WHERE id = ?",
                (student_id,)
            )

    if student is not None:
        log_activity(
            "Student Deleted",
            f"Deleted {student['name']} (Roll: {student['roll']})"
        )

    return redirect(url_for("home"))


# EDIT AND UPDATE STUDENT
@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
@role_required("admin")
def edit_student(student_id):
    with get_db() as db:
        student = db.execute(
            "SELECT * FROM students WHERE id = ?",
            (student_id,)
        ).fetchone()

        if student is None:
            return "Student not found", 404

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            roll = request.form.get("roll", "").strip()
            course = request.form.get("course", "").strip()

            if not name or not roll or not course:
                return "All fields are required", 400

            try:
                db.execute("""
                    UPDATE students
                    SET name = ?, roll = ?, course = ?
                    WHERE id = ?
                """, (name, roll, course, student_id))
                log_activity(
                    "Student Updated",
                    f"Updated {name} (Roll: {roll})",
                    db
                )
                return redirect(url_for("home"))

            except sqlite3.IntegrityError:
                return "Roll number already exists", 409

    return render_template("edit.html", student=student)


# REPORTS AND ANALYTICS
@app.route("/reports")
@role_required("admin", "teacher")
def reports():
    # ANALYTICS DATE FILTER
    period = request.args.get("period", "30")

    if period == "custom":
        start_value = request.args.get("start_date", "")
        end_value = request.args.get("end_date", "")

        start_date = get_valid_attendance_date(start_value)
        end_date = get_valid_attendance_date(end_value)

        if not start_date or not end_date:
            return "Invalid date range", 400

        start_date = datetime.strptime(
            start_date, "%Y-%m-%d"
        ).date()

        end_date = datetime.strptime(
            end_date, "%Y-%m-%d"
        ).date()

        if start_date > end_date:
            return "Start date cannot be after end date", 400

    elif period in ("7", "30"):
        end_date = date.today()
        start_date = end_date - timedelta(days=int(period) - 1)

    else:
        return "Invalid analytics period", 400

    start_date_value = start_date.isoformat()
    end_date_value = end_date.isoformat()

    with get_db() as db:

        # Total students
        total = db.execute(
            "SELECT COUNT(*) AS count FROM students"
        ).fetchone()["count"]

        # Total courses
        course_count = db.execute(
            "SELECT COUNT(DISTINCT course) AS count FROM students"
        ).fetchone()["count"]

        # Course distribution
        course_stats = db.execute("""
            SELECT course, COUNT(*) AS student_count
            FROM students
            GROUP BY course
            ORDER BY student_count DESC
        """).fetchall()

        # Recently added students
        recent_students = db.execute("""
            SELECT * FROM students
            ORDER BY id DESC
            LIMIT 5
        """).fetchall()
        # RECENT ACTIVITY
        recent_activities = db.execute("""
            SELECT username, action, details, created_at
            FROM activity_logs
            ORDER BY id DESC
            LIMIT 10
        """).fetchall()
        # Overall attendance summary
        attendance_summary = db.execute("""
            SELECT
                COUNT(*) AS total_records,
                COALESCE(SUM(
                    CASE WHEN status = 'Present' THEN 1 ELSE 0 END
                ), 0) AS present_count,
                COALESCE(SUM(
                    CASE WHEN status = 'Absent' THEN 1 ELSE 0 END
                ), 0) AS absent_count
            FROM attendance
        """).fetchone()

        # Individual student attendance
        student_attendance = db.execute("""
            SELECT
                s.id,
                s.name,
                s.roll,
                s.course,
                COUNT(a.id) AS total_days,
                COALESCE(SUM(
                    CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END
                ), 0) AS present_days
            FROM students s
            LEFT JOIN attendance a
                ON s.id = a.student_id
            GROUP BY s.id, s.name, s.roll, s.course
            ORDER BY s.name ASC
        """).fetchall()

        # Attendance history - latest 10 dates
        attendance_history = db.execute("""
            SELECT
                attendance_date,
                COUNT(*) AS total_students,
                COALESCE(SUM(
                    CASE WHEN status = 'Present' THEN 1 ELSE 0 END
                ), 0) AS present_count,
                COALESCE(SUM(
                    CASE WHEN status = 'Absent' THEN 1 ELSE 0 END
                ), 0) AS absent_count
            FROM attendance
            GROUP BY attendance_date
            ORDER BY attendance_date DESC
            LIMIT 10
        """).fetchall()


        # FILTERED DAILY ATTENDANCE TREND
        attendance_trend = db.execute("""
            SELECT
                attendance_date,
                SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END)
                    AS present_count,
                SUM(CASE WHEN status = 'Absent' THEN 1 ELSE 0 END)
                    AS absent_count
            FROM attendance
            WHERE attendance_date BETWEEN ? AND ?
            GROUP BY attendance_date
            ORDER BY attendance_date ASC
        """, (start_date, end_date)).fetchall()

        # FILTERED PRESENT / ABSENT DISTRIBUTION
        filtered_distribution = db.execute("""
            SELECT
                COUNT(*) AS total_records,
                COALESCE(SUM(
                    CASE WHEN status = 'Present' THEN 1 ELSE 0 END
                ), 0) AS present_count,
                COALESCE(SUM(
                    CASE WHEN status = 'Absent' THEN 1 ELSE 0 END
                ), 0) AS absent_count
            FROM attendance
            WHERE attendance_date BETWEEN ? AND ?
        """, (start_date, end_date)).fetchone()

        # FILTERED STUDENT ATTENDANCE
        filtered_student_attendance = db.execute("""
            SELECT
                s.name,
                s.roll,
                COUNT(a.id) AS total_days,
                COALESCE(SUM(
                    CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END
                ), 0) AS present_days
            FROM students s
            LEFT JOIN attendance a
                ON s.id = a.student_id
                AND a.attendance_date BETWEEN ? AND ?
            GROUP BY s.id, s.name, s.roll
            ORDER BY s.name ASC
        """, (start_date, end_date)).fetchall()


    # Calculate course percentages
    course_data = []

    for item in course_stats:
        percentage = (
            round(item["student_count"] / total * 100, 1)
            if total else 0
        )

        course_data.append({
            "course": item["course"],
            "student_count": item["student_count"],
            "percentage": percentage
        })

    
    # PREPARE ATTENDANCE TREND CHART DATA
    trend_labels = [
        str(item["attendance_date"])
        for item in attendance_trend
    ]

    trend_present = [
        item["present_count"]
        for item in attendance_trend
    ]

    trend_absent = [
        item["absent_count"]
        for item in attendance_trend
    ]

    # PREPARE PRESENT / ABSENT DISTRIBUTION
    filtered_present = filtered_distribution["present_count"]
    filtered_absent = filtered_distribution["absent_count"]

    # PREPARE STUDENT ATTENDANCE CHART
    filtered_student_data = []

    for student in filtered_student_attendance:
        total_days = student["total_days"]
        present_days = student["present_days"]

        percentage = (
            round(present_days / total_days * 100, 1)
            if total_days else 0
        )

        filtered_student_data.append({
    "name": student["name"],
    "roll": student["roll"],
    "present_days": present_days,
    "total_days": total_days,
    "percentage": percentage
})

    # PREPARE COURSE CHART
    course_labels = [
        item["course"] for item in course_data
    ]

    course_values = [
        item["student_count"] for item in course_data
    ]


    # Overall attendance calculations
    attendance_total = attendance_summary["total_records"]
    attendance_present = attendance_summary["present_count"]
    attendance_absent = attendance_summary["absent_count"]

    attendance_rate = (
        round(attendance_present / attendance_total * 100, 1)
        if attendance_total else 0
    )

    # Individual student percentages
    attendance_data = []

    for student in student_attendance:
        total_days = student["total_days"]
        present_days = student["present_days"]

        percentage = (
            round(present_days / total_days * 100, 1)
            if total_days else 0
        )

        attendance_data.append({
            "name": student["name"],
            "roll": student["roll"],
            "course": student["course"],
            "total_days": total_days,
            "present_days": present_days,
            "percentage": percentage
        })

    # RETURN AFTER THE LOOP
    return render_template(
        "reports.html",
        total=total,
        course_count=course_count,
        course_stats=course_data,
        recent_students=recent_students,
        attendance_total=attendance_total,
        attendance_present=attendance_present,
        attendance_absent=attendance_absent,
        attendance_rate=attendance_rate,
        attendance_data=attendance_data,
        attendance_history=attendance_history,
        period=period,
        start_date=start_date_value,
        end_date=end_date_value,
        trend_labels=trend_labels,
        trend_present=trend_present,
        trend_absent=trend_absent,
        filtered_present=filtered_present,
        filtered_absent=filtered_absent,
        course_labels=course_labels,
        course_values=course_values,
        filtered_student_data=filtered_student_data,
        recent_activities=recent_activities
    )


# ATTENDANCE MANAGEMENT

def get_valid_attendance_date(value):
    """Validate attendance date and return YYYY-MM-DD."""
    try:
        return datetime.strptime(value, "%Y-%m-%d").date().isoformat()
    except (ValueError, TypeError):
        return None


# VIEW ATTENDANCE
@app.route("/attendance")
@role_required("admin", "teacher")
def attendance():
    selected_date = get_valid_attendance_date(
        request.args.get("date", date.today().isoformat())
    )

    if not selected_date:
        return "Invalid attendance date", 400

    with get_db() as db:
        students = db.execute("""
            SELECT
                s.id,
                s.name,
                s.roll,
                s.course,
                COALESCE(a.status, 'Absent') AS status
            FROM students s
            LEFT JOIN attendance a
                ON s.id = a.student_id
                AND a.attendance_date = ?
            ORDER BY s.id ASC
        """, (selected_date,)).fetchall()

    return render_template(
        "attendance.html",
        students=students,
        selected_date=selected_date
    )


# SAVE MANUAL ATTENDANCE
@app.route("/attendance/save", methods=["POST"])
@role_required("admin", "teacher")
def save_attendance():
    selected_date = get_valid_attendance_date(
        request.form.get("date")
    )

    if not selected_date:
        return "Invalid attendance date", 400

    with get_db() as db:

        students = db.execute(
            "SELECT id FROM students"
        ).fetchall()

        present_count = 0
        absent_count = 0

        for student in students:
            student_id = student["id"]

            status = request.form.get(
                f"status_{student_id}"
            )

            if status not in ("Present", "Absent"):
                return "Invalid attendance status", 400

            if status == "Present":
                present_count += 1
            else:
                absent_count += 1

            db.execute("""
                INSERT INTO attendance
                    (student_id, attendance_date, status)
                VALUES (?, ?, ?)
                ON CONFLICT (student_id, attendance_date)
                DO UPDATE SET status = excluded.status
            """, (student_id, selected_date, status))

    log_activity(
        "Manual Attendance",
        f"Saved attendance for {selected_date}: "
        f"{present_count} Present, {absent_count} Absent"
    )

    return redirect(url_for(
        "attendance",
        date=selected_date
    ))


# BULK AUTOMATIC ATTENDANCE
@app.route("/attendance/bulk", methods=["POST"])
@role_required("admin", "teacher")
def bulk_attendance():
    selected_date = get_valid_attendance_date(
        request.form.get("date")
    )

    if not selected_date:
        return "Invalid attendance date", 400

    with get_db() as db:

        students = db.execute(
            "SELECT id FROM students"
        ).fetchall()

        for student in students:
            db.execute("""
                INSERT INTO attendance
                    (student_id, attendance_date, status)
                VALUES (?, ?, 'Present')
                ON CONFLICT (student_id, attendance_date)
                DO UPDATE SET status = 'Present'
            """, (student["id"], selected_date))

    log_activity(
        "Bulk Attendance",
        f"Marked {len(students)} students Present for {selected_date}"
    )

    return redirect(url_for(
        "attendance",
        date=selected_date
    ))


# EXPORT ATTENDANCE TO CSV
@app.route("/attendance/export")
@role_required("admin")
def export_attendance_csv():
    selected_date = request.args.get(
        "date", date.today().isoformat()
    )

    valid_date = get_valid_attendance_date(selected_date)

    if not valid_date:
        return "Invalid attendance date", 400

    with get_db() as db:
        records = db.execute("""
            SELECT
                a.attendance_date,
                s.roll,
                s.name,
                s.course,
                a.status
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            WHERE a.attendance_date = ?
            ORDER BY s.roll ASC
        """, (valid_date,)).fetchall()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Attendance Date",
        "Roll Number",
        "Student Name",
        "Course",
        "Status"
    ])

    for record in records:
        writer.writerow([
            record["attendance_date"],
            record["roll"],
            record["name"],
            record["course"],
            record["status"]
        ])

    filename = f"attendance_{valid_date}.csv"

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
                f"attachment; filename={filename}"
        }
    )


# EXPORT STUDENTS TO CSV
@app.route("/export")
@role_required("admin")
def export_students():
    with get_db() as db:
        students = db.execute("""
            SELECT id, name, roll, course
            FROM students
            ORDER BY id DESC
        """).fetchall()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["ID", "Student Name", "Roll Number", "Course"])

    for student in students:
        writer.writerow([
            student["id"],
            student["name"],
            student["roll"],
            student["course"]
        ])

    response = make_response(output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = (
        "attachment; filename=student_report.csv"
    )

    return response


# ADMIN USER MANAGEMENT
@app.route("/users", methods=["GET", "POST"])
@role_required("admin")
def manage_users():

    message = None
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "")
        student_id = request.form.get("student_id", "")

        if not username or not password:
            error = "Username and password are required."

        elif role not in ("teacher", "student"):
            error = "Please select a valid role."

        elif len(password) < 6:
            error = "Password must contain at least 6 characters."

        else:
            try:
                with get_db() as db:

                    if role == "student":
                        if not student_id:
                            error = "Please select a student."

                        else:
                            student = db.execute(
                                "SELECT id FROM students WHERE id = ?",
                                (student_id,)
                            ).fetchone()

                            if student is None:
                                error = "Selected student does not exist."

                            else:
                                linked = db.execute("""
                                    SELECT id FROM admins
                                    WHERE student_id = ?
                                """, (student_id,)).fetchone()

                                if linked:
                                    error = "This student already has a login account."

                    if not error:
                        db.execute("""
                            INSERT INTO admins
                                (username, password_hash, role, student_id)
                            VALUES (?, ?, ?, ?)
                        """, (
                            username,
                            generate_password_hash(password),
                            role,
                            student_id if role == "student" else None
                        ))

                        message = "User account created successfully."

            except (sqlite3.IntegrityError, psycopg.IntegrityError):
                error = "This username already exists."

    with get_db() as db:
        users = db.execute("""
            SELECT id, username, role, student_id, is_active
            FROM admins
            WHERE role IN ('teacher', 'student')
            ORDER BY id DESC
        """).fetchall()

        students = db.execute("""
            SELECT id, name, roll, course
            FROM students
            ORDER BY name ASC
        """).fetchall()

    return render_template(
        "users.html",
        users=users,
        students=students,
        message=message,
        error=error
    )
# DEACTIVATE USER ACCOUNT
@app.route("/users/deactivate/<int:user_id>", methods=["POST"])
@role_required("admin")
def deactivate_user(user_id):

    with get_db() as db:
        user = db.execute("""
            SELECT username, role, is_active
            FROM admins
            WHERE id = ? AND role IN ('teacher', 'student')
        """, (user_id,)).fetchone()

        if user is None:
            return "User not found", 404

        if user["is_active"]:
            db.execute("""
                UPDATE admins
                SET is_active = 0
                WHERE id = ?
            """, (user_id,))

            log_activity(
                "Account Deactivated",
                f"Deactivated {user['role']} account: {user['username']}",
                db
            )

    return redirect(url_for("manage_users"))


# ACTIVATE USER ACCOUNT
@app.route("/users/activate/<int:user_id>", methods=["POST"])
@role_required("admin")
def activate_user(user_id):

    with get_db() as db:
        user = db.execute("""
            SELECT username, role, is_active
            FROM admins
            WHERE id = ? AND role IN ('teacher', 'student')
        """, (user_id,)).fetchone()

        if user is None:
            return "User not found", 404

        if not user["is_active"]:
            db.execute("""
                UPDATE admins
                SET is_active = 1
                WHERE id = ?
            """, (user_id,))

            log_activity(
                "Account Activated",
                f"Activated {user['role']} account: {user['username']}",
                db
            )

    return redirect(url_for("manage_users"))

# STUDENT DASHBOARD
@app.route("/student/dashboard")
@role_required("student")
def student_dashboard():

    student_id = session.get("student_id")

    if not student_id:
        return "Student account is not linked to a student record.", 403

    with get_db() as db:

        # Get only the logged-in student's details
        student = db.execute("""
            SELECT id, name, roll, course
            FROM students
            WHERE id = ?
        """, (student_id,)).fetchone()

        if student is None:
            return "Student record not found.", 404

        # Get only the logged-in student's attendance
        attendance_records = db.execute("""
            SELECT attendance_date, status
            FROM attendance
            WHERE student_id = ?
            ORDER BY attendance_date DESC
        """, (student_id,)).fetchall()

        # Calculate attendance percentage
        total_days = len(attendance_records)

        present_days = sum(
            1 for record in attendance_records
            if record["status"] == "Present"
        )

        attendance_percentage = (
            round(present_days / total_days * 100, 1)
            if total_days else 0
        )

    return render_template(
        "student_dashboard.html",
        student=student,
        attendance_records=attendance_records,
        total_days=total_days,
        present_days=present_days,
        attendance_percentage=attendance_percentage
    )

# RUN APPLICATION
if __name__ == "__main__":
    init_db()
    app.run(debug=False)
