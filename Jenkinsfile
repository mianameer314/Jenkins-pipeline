pipeline {
    agent {
        label 'fa23-bai-021-linux'
    }

    triggers {
        pollSCM('* * * * *')
    }

    environment {
        RECEIVER_URL = 'http://host.docker.internal:5001/report'
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out source code from GitHub...'
                checkout scm
            }
        }

        stage('Environment Check') {
            steps {
                echo "=========================================="
                echo "Job Name     : ${env.JOB_NAME}"
                echo "Build Number : ${env.BUILD_NUMBER}"
                echo "Agent Name   : ${env.NODE_NAME}"
                echo "=========================================="
                sh 'python3 --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                echo 'Setting up Python virtual environment and installing dependencies...'
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --upgrade pip
                    .venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                echo 'Executing automated tests...'
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '.venv/bin/python -m pytest tests/test_portal.py -v'
                }
            }
        }

        stage('Generate Report') {
            steps {
                echo 'Generating structured JSON test report...'
                sh '.venv/bin/python run_tests_with_report.py --always-save'
            }
        }

        stage('Archive Artifacts') {
            steps {
                echo 'Archiving test-report.json in Jenkins...'
                archiveArtifacts artifacts: 'test-report.json', fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                echo "Sending test-report.json to local receiver at ${env.RECEIVER_URL}..."
                sh '''
                    curl -f -s -X POST \
                        -H "Content-Type: application/json" \
                        -d @test-report.json \
                        "${RECEIVER_URL}"
                '''
            }
        }
    }

    post {
        always {
            echo "Pipeline completed with status: ${currentBuild.currentResult}"
        }
    }
}
