
pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                git branch: 'main',
                    url: 'https://github.com/ljnanashree/Student-Management-System.git'
            }
        }

        stage('Check Python') {
            steps {
                bat '"C:/Users/ljnan/AppData/Local/Programs/Python/Python311/python.exe" --version'
            }
        }

        stage('Create Virtual Environment') {
            steps {
                bat '"C:/Users/ljnan/AppData/Local/Programs/Python/Python311/python.exe" -m venv .venv'
            }
        }

        stage('Install Dependencies') {
            steps {
                bat '"%WORKSPACE%\\.venv\\Scripts\\python.exe" -m pip install --upgrade pip'
                bat '"%WORKSPACE%\\.venv\\Scripts\\python.exe" -m pip install -r requirements.txt'
            }
        }

        stage('Run Automated Tests') {
            steps {
                bat '"%WORKSPACE%\\.venv\\Scripts\\python.exe" -m pytest test_app.py -q'
            }
        }
    }

    post {
        success {
            echo 'Student Management System tests passed!'
        }
        failure {
            echo 'Pipeline failed. Check the Console Output.'
        }
    }
}
