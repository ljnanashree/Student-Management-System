# 🎓 Student Management System

A modern, user-friendly **Student Management System** built using Python and Flask. The application provides student record management, attendance tracking, role-based authentication, reports, analytics, activity monitoring, and CSV exports through a responsive dashboard interface.

🐍 Python 3.11+
🌶️ Flask
🧪 31 Tests Passed
🔧 Jenkins Continuous Integration
🚀 Deployed on Render

---

## 📌 Project Overview

The Student Attendance Management System is a web-based application developed using Python and Flask to simplify student information management and attendance tracking.

The application provides separate access for administrators, teachers, and students.

Administrators and authorized teachers can manage student information, record attendance, monitor attendance percentages, generate analytical reports, and manage user accounts.

Students can access their personal dashboard and view their attendance information.

The system uses PostgreSQL for production database management and SQLite for automated testing.

## ✨ Features

### 👨‍🎓 Student Management
- ➕ Add new student records.
- 📋 View all registered students.
- ✏️ Edit existing student information.
- 🗑️ Delete student records.
- 🔍 Search student records.
- ✅ Validate required student information.
- 🔒 Prevent duplicate roll numbers.

### 🔐 Authentication and User Management
- 👤 Role-based login for administrators, teachers, and students.
- 🔑 Secure password hashing.
- 🛡️ Protected application routes.
- 🔐 Role-based access control.
- 🚪 Secure logout functionality.
- 👨‍🏫 Create and manage teacher and student accounts.
- 🔄 Activate and deactivate user accounts.
- 🔗 Link student accounts with student records.
- 📝 Activity logging for important administrative actions.

### 🎓 Student Dashboard
- 📊 Dedicated student dashboard.
- 👤 View personal student information.
- 📅 View attendance records.
- 📈 Monitor attendance percentage.
- ✅ Track attendance status.

### 📅 Attendance Management
- 📋 View the attendance management dashboard.
- ✅ Mark students as Present or Absent manually.
- ⚡ Perform bulk attendance marking.
- ✏️ Correct attendance records.
- 🔒 Prevent duplicate attendance records for the same student and date.
- 📆 View attendance history by selecting a date.
- ✔️ Validate attendance dates.
- 📊 Track individual student attendance.

### 📊 Reports and Analytics
- 📈 Interactive reports and analytics dashboard.
- 📅 Daily attendance trend visualization.
- 🥧 Present vs Absent doughnut chart.
- 📚 Course-wise student distribution chart.
- 👨‍🎓 Student-wise attendance percentage chart.
- 📊 Calculate individual attendance percentages.
- 🔎 Filter reports by date range.
- 📅 View attendance history.
- 📋 Display total attendance, present, and absent records.
- 📚 Monitor course distribution.

### 🚨 Dashboard Notifications
- ⚠️ Low Attendance Alerts for students below 75%.
- 🔔 Attendance Missing notifications.
- 📝 Recent Activities notifications.
- 🔍 Identify students without attendance records.

### 📈 Attendance Visualization
- 🟢 Color-coded attendance status badges.
- 🔴 Low attendance indicators.
- 🟢 Good attendance indicators.
- ⚪ Not Recorded status for students without attendance records.
- 📊 Visual attendance progress bars.

### 📝 Activity Monitoring
- ➕ Track student additions.
- ✏️ Track student updates.
- 🗑️ Track student deletions.
- 📅 Record manual attendance activities.
- ⚡ Record bulk attendance activities.
- 📋 Display recent activities in the Reports dashboard.

### 📥 CSV Export
- 📄 Export student records as CSV.
- 📊 Export attendance records as CSV.
- 📅 Download attendance for a selected date.
- 📁 Organize exported information for further analysis.

### 🎨 User Interface and Theme
- 💻 Modern dashboard interface.
- 📱 Responsive page layouts.
- 📌 Sidebar navigation.
- 🌙 Light and dark theme toggle.
- 🎨 Consistent styling across application pages.
- 📊 Interactive charts and visual elements.

### 🧪 Automated Testing
- 🧪 Pytest-based automated test suite.
- 🔐 Authentication and protected route testing.
- 👨‍🎓 Student management testing.
- 📅 Attendance management testing.
- 📊 Reports and analytics testing.
- 📥 CSV export testing.
- 📝 Activity logging testing.

**Latest confirmed test result: 31 tests passed.**

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| 🐍 Python 3.11+ | Core programming language |
| 🌶️ Flask | Web application framework |
| 🗄️ SQLite | Test database |
| 🐘 PostgreSQL | Production database |
| 🌐 HTML5 | Web page structure |
| 🎨 CSS3 | Dashboard styling |
| ⚡ JavaScript | Interactive functionality and theme toggle |
| 📊 Chart.js | Data visualization |
| 🧩 Jinja2 | Dynamic HTML templates |
| 🧪 pytest | Automated testing |
| 🚀 Gunicorn | Production WSGI server |
| 🔀 Git & GitHub | Version control |
| 🔧 Jenkins | Continuous Integration |
| ⚙️ GitHub Actions | Repository workflow automation |
| ☁️ Render | Cloud deployment |

## 📁 Project Structure

```text
Student-Management-System/
│
├── .github/
│   └── workflows/
│       └── python-tests.yml
│
├── static/
│   ├── style.css
│   └── theme.js
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── edit.html
│   ├── attendance.html
│   ├── reports.html
│   ├── student_dashboard.html
│   └── users.html
│
├── Jenkinsfile
├── app.py
├── test_app.py
├── backup_app_old.py
├── migrate_data.py
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ljnanashree/Student-Management-System.git
```

### 2. Open the project folder

```bash
cd Student-Management-System
```

### 3. Create a virtual environment

```bash
py -m venv venv
```

### 4. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure environment variables

Configure the environment variables required by the application:

- SECRET_KEY – Flask session security key.
- DATABASE_URL – PostgreSQL database connection URL.
- ADMIN_PASSWORD – Initial administrator password.

Use appropriate values for your environment. Never commit passwords, secret keys, or database credentials to GitHub.

## ▶️ Run the Application

After configuring the required environment variables, start the application:

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

Log in using your configured administrator credentials.

## 🧪 Run Automated Tests

Run the following command:

```bash
python -m pytest test_app.py -v
```

**Latest confirmed result: 31 tests passed.**

The test suite covers:

- 🔐 Login and authentication.
- 🛡️ Protected routes and role-based access.
- ➕ Student addition, editing, and deletion.
- 🔒 Duplicate roll number prevention.
- 🔍 Student search.
- 👥 User management.
- 📊 Reports and analytics.
- 📅 Manual attendance.
- ⚡ Bulk attendance.
- ✏️ Attendance correction.
- 🔒 Duplicate attendance prevention.
- 📆 Attendance history.
- 📈 Attendance analytics.
- 📥 Student and attendance CSV exports.
- 📝 Activity logging.

---

## 🔄 Continuous Integration – Jenkins

This project uses Jenkins to automate the testing process through a Continuous Integration pipeline.

**Jenkins Pipeline Job Name:**

Student-Management-System-CI

The pipeline configuration is maintained in the `Jenkinsfile` located in the root directory of the GitHub repository.

### 🔧 Jenkins Pipeline Stages

1. **Checkout** – Retrieves the latest source code from the GitHub main branch.
2. **Check Python** – Verifies the configured Python 3.11 installation.
3. **Create Virtual Environment** – Creates an isolated `.venv` environment in the Jenkins workspace.
4. **Install Dependencies** – Upgrades pip and installs the required packages from `requirements.txt`.
5. **Run Automated Tests** – Executes the Pytest test suite using:

```bash
python -m pytest test_app.py -q
```

### 🔄 Automatic Source Code Polling

Jenkins is configured to poll the GitHub repository approximately every five minutes.

When Jenkins detects changes in the repository, it can automatically trigger a new pipeline build and execute the automated tests.

### 🏆 Latest Verified Jenkins Build

| Build Information | Result |
|---|---|
| Jenkins Job | Student-Management-System-CI |
| Build Number | #6 |
| GitHub Branch | main |
| Commit ID | b36bc50 |
| Python Version | 3.11.9 |
| Automated Testing | Pytest |
| Tests Passed | 31 |
| Execution Time | 23.79 seconds |
| Build Status | SUCCESS |

**Latest verified result:**

```text
31 passed in 23.79s

Student Management System tests passed!

Finished: SUCCESS
```

This confirms that Jenkins successfully checked out the GitHub repository, installed the required dependencies, and executed all 31 automated tests.

---

## 🔄 GitHub Actions

The repository also contains a GitHub Actions workflow under `.github/workflows/`.

Jenkins is the CI pipeline described above. GitHub Actions is a separate repository workflow.

## 🚀 Live Deployment

The application is deployed using Render.

- ☁️ Hosting Platform: Render
- 🔗 Source Code: GitHub
- 🐘 Production Database: PostgreSQL
- 🔧 Continuous Integration: Jenkins
- ⚙️ Additional Workflow: GitHub Actions
- 🚀 Production Server: Gunicorn

**Live Application:**

https://student-management-system-j6en.onrender.com

**GitHub Repository:**

https://github.com/ljnanashree/Student-Management-System

---

## 🔮 Future Improvements

- 📸 Student profile photographs and document uploads.
- 📄 PDF report generation.
- 📧 Email notifications for low attendance.
- 🎨 Advanced dashboard customization.
- 🔎 Advanced filtering and pagination.
- 📊 More detailed student performance analytics.
- 📈 Improved reporting and data visualization.

---

## 👩‍💻 Author

**ljnanashree**

- GitHub: @ljnanashree
- Repository: Student Attendance Management System

---

⭐ If you find this project useful, consider giving the repository a star!