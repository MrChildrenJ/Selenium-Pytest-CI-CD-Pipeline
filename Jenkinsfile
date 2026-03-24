pipeline {
    agent any

    environment {
        PYTHON_VERSION = '3.11'
        REPORTS_DIR    = 'reports'
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timestamps()
        timeout(time: 30, unit: 'MINUTES')
    }

    stages {
        stage('Setup') {
            steps {
                echo 'Setting up Python virtual environment...'
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('API Tests') {
            steps {
                echo 'Running TodoMVC API tests...'
                sh '''
                    . .venv/bin/activate
                    mkdir -p ${REPORTS_DIR}
                    pytest api_tests/tests/ \
                        -v \
                        -m api \
                        --html=${REPORTS_DIR}/api_report.html \
                        --self-contained-html \
                        --junit-xml=${REPORTS_DIR}/api_results.xml \
                        || true
                '''
            }
            post {
                always {
                    junit "${REPORTS_DIR}/api_results.xml"
                    publishHTML(target: [
                        allowMissing: false,
                        alwaysLinkToLastBuild: true,
                        keepAll: true,
                        reportDir: "${REPORTS_DIR}",
                        reportFiles: 'api_report.html',
                        reportName: 'API Test Report'
                    ])
                }
            }
        }

        stage('UI Tests') {
            steps {
                echo 'Running SauceDemo Selenium UI tests...'
                sh '''
                    . .venv/bin/activate
                    mkdir -p ${REPORTS_DIR}
                    pytest selenium_tests/tests/ \
                        -v \
                        --headless \
                        --html=${REPORTS_DIR}/ui_report.html \
                        --self-contained-html \
                        --junit-xml=${REPORTS_DIR}/ui_results.xml \
                        || true
                '''
            }
            post {
                always {
                    junit "${REPORTS_DIR}/ui_results.xml"
                    publishHTML(target: [
                        allowMissing: false,
                        alwaysLinkToLastBuild: true,
                        keepAll: true,
                        reportDir: "${REPORTS_DIR}",
                        reportFiles: 'ui_report.html',
                        reportName: 'UI Test Report'
                    ])
                }
            }
        }

        stage('Combined Report') {
            steps {
                echo 'Generating combined test summary...'
                sh '''
                    . .venv/bin/activate
                    python3 scripts/generate_summary.py
                '''
            }
        }
    }

    post {
        always {
            echo 'Pipeline complete. Archiving reports...'
            archiveArtifacts artifacts: 'reports/**/*.html', fingerprint: true
        }
        success {
            echo 'All tests passed!'
        }
        failure {
            echo 'Some tests failed. Check reports for details.'
        }
    }
}
