# 🎓 Student Management System

A modern, user-friendly **Student Management System** built using Python and Flask. This web application provides student record management, attendance tracking, role-based authentication, reports, analytics, activity monitoring, and CSV exports through a responsive dashboard interface.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.3-black?logo=flask)
![Tests](https://img.shields.io/badge/Tests-31%20Passed-brightgreen?logo=pytest)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI-green?logo=githubactions)
![Deployment](https://img.shields.io/badge/Deployment-Render-purple?logo=render)

---

## 📌 Project Overview

The **Student Management System** is a web-based application developed using Python and Flask to simplify student information management and attendance tracking.

The application provides separate access for administrators, teachers, and students. Administrators and authorized teachers can manage student information, record attendance, monitor attendance percentages, generate analytical reports, and manage user accounts. Students can access their personal dashboard and view their attendance information.

The system uses PostgreSQL for production database management and SQLite for automated testing.

## ✨ Features

### 👨‍🎓 Student Management
- Add new student records.
- View all registered students.
- Edit existing student information.
- Delete student records.
- Search student records.
- Validate required student information.
- Prevent duplicate roll numbers.

### 🔐 Authentication and User Management
- Role-based login for administrators, teachers, and students.
- Secure password hashing.
- Protected application routes.
- Role-based access control.
- Secure logout functionality.
- Create and manage teacher and student accounts.
- Activate and deactivate user accounts.
- Link student accounts with student records.
- Activity logging for important administrative actions.

### 🎓 Student Dashboard
- Dedicated student dashboard.
- View personal student information.
- View attendance records.
- Monitor attendance percentage.
- Track attendance status.

### 📅 Attendance Management
- View the attendance management dashboard.
- Mark students as Present or Absent manually.
- Perform bulk attendance marking.
- Correct attendance records.
- Prevent duplicate attendance records for the same student and date.
- View attendance history by selecting a date.
- Validate attendance dates.
- Track individual student attendance.

### 📊 Reports and Analytics
- Interactive reports and analytics dashboard.
- Daily attendance trend visualization.
- Present vs Absent doughnut chart.
- Course-wise student distribution chart.
- Student-wise attendance percentage chart.
- Calculate individual attendance percentages.
- Filter reports by date range.
- View attendance history.
- Display total attendance, present, and absent records.
- Monitor course distribution.

### 🚨 Dashboard Notifications
- Low Attendance Alerts for students below 75%.
- Attendance Missing notifications.
- Recent Activities notifications.
- Identify students without attendance records.

### 📈 Attendance Visualization
- Color-coded attendance status badges.
- Low attendance indicators.
- Good attendance indicators.
- Not Recorded status for students without attendance records.
- Visual attendance progress bars.

### 📝 Activity Monitoring
- Track student additions.
- Track student updates.
- Track student deletions.
- Record manual attendance activities.
- Record bulk attendance activities.
- Display recent activities in the Reports dashboard.

### 📥 CSV Export
- Export student records as CSV.
- Export attendance records as CSV.
- Download attendance for a selected date.
- Organize exported information for further analysis.

### 🎨 User Interface and Theme
- Modern dashboard interface.
- Responsive page layouts.
- Sidebar navigation.
- Light and dark theme toggle.
- Consistent styling across application pages.
- Interactive charts and visual elements.

### 🧪 Automated Testing
- Pytest-based automated test suite.
- Authentication and protected route testing.
- Student management testing.
- Attendance management testing.
- Reports and analytics testing.
- CSV export testing.
- Activity logging testing.

**Latest confirmed test result: 31 tests passed.**

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.11+ | Core programming language |
| Flask | Web application framework |
| SQLite | Test database |
| PostgreSQL | Production database |
| HTML5 | Web page structure |
| CSS3 | Dashboard styling |
| JavaScript | Interactive functionality and theme toggle |
| Chart.js | Data visualization |
| Jinja2 | Dynamic HTML templates |
| pytest | Automated testing |
| Gunicorn | Production WSGI server |
| Git & GitHub | Version control |
| GitHub Actions | Continuous integration |
| Render | Cloud deployment |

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
├── app.py
├── Jenkinsfile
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

Windows:

```powershell
py -m venv venv
```

### 4. Activate the virtual environment

```powershell
venv\Scripts\activate
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure environment variables

Configure the environment variables required by the application:

- `SECRET_KEY` – Flask session security key.
- `DATABASE_URL` – PostgreSQL database connection URL.
- `ADMIN_USERNAME` – Initial administrator username.
- `ADMIN_PASSWORD` – Initial administrator password.

Use appropriate values for your environment. Never commit passwords, secret keys, or database credentials to GitHub.

## ▶️ Run the Application

After configuring the required environment variables, start the application:

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
Log in using your configured administrator credentials.

## 🧪 Run Automated Tests

Run the following command:

bash
python -m pytest test_app.py -v

**Latest confirmed result: 31 tests passed.**

The test suite covers:

- Login and authentication.
- Protected routes and role-based access.
- Student addition, editing, and deletion.
- Duplicate roll number prevention.
- Student search.
- User management.
- Reports and analytics.
- Manual attendance.
- Bulk attendance.
- Attendance correction.
- Duplicate attendance prevention.
- Attendance history.
- Attendance analytics.
- Student and attendance CSV exports.
- Activity logging.

## 🔄 Continuous Integration – GitHub Actions

This project uses GitHub Actions to automate testing.

Whenever code is pushed to the `main` branch or a pull request is created, the configured workflow installs dependencies and executes the automated test suite.

View workflow results:

[GitHub Actions – Student Management System](https://github.com/ljnanashree/Student-Management-System/actions)

## 🚀 Live Deployment

The application is deployed using **Render**.

- **Hosting platform:** Render
- **Source code:** GitHub
- **Production database:** PostgreSQL
- **Continuous integration:** GitHub Actions
- **Production server:** Gunicorn

**Live Application:**
https://student-management-system-j6en.onrender.com

## 🚀 Continuous Integration – Jenkins

This project uses Jenkins to automate testing through a Continuous Integration pipeline.

**Jenkins Job:** `Student-Management-System-CI`

### Jenkins Pipeline Stages

1. **Checkout:** Retrieves the latest source code from the GitHub `main` branch.
2. **Check Python:** Verifies Python 3.11.9.
3. **Create Virtual Environment:** Creates an isolated Python virtual environment.
4. **Install Dependencies:** Installs the packages listed in `requirements.txt`.
5. **Run Automated Tests:** Executes the Pytest test suite.

### Automatic Build Trigger

Jenkins uses Poll SCM to check the GitHub repository approximately every five minutes. When changes are detected, Jenkins can automatically start a new build.

### Latest Verified Build

| Detail | Result |
|---|---|
| Build Number | #6 |
| Commit | b36bc50 |
| Build Status | SUCCESS |
| Automated Tests | 31 passed |
| Execution Time | 23.79 seconds |

The pipeline successfully completed all automated tests.

## 🔮 Future Improvements

- Student profile photographs and document uploads.
- PDF report generation.
- Email notifications for low attendance.
- Advanced dashboard customization.
- Advanced filtering and pagination.
- More detailed student performance analytics.
- Improved reporting and data visualization.

## 👩‍💻 Author

**ljnanashree**

- GitHub: [@ljnanashree](https://github.com/ljnanashree)
- Repository: [Student Management System](https://github.com/ljnanashree/Student-Management-System)

⭐ If you find this project useful, consider giving the repository a star!