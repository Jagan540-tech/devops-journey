// Declarative pipeline - configure the job as "Pipeline script from SCM"
// Requires Jenkins credential: ID = dockerhub-creds (Username with password)
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    triggers {
        githubPush()   // fired by the GitHub webhook (via ngrok if Jenkins is local)
    }

    environment {
        // Creates DOCKERHUB_CREDS_USR and DOCKERHUB_CREDS_PSW (masked as **** in logs)
        DOCKERHUB_CREDS = credentials('dockerhub-creds')
        IMAGE_NAME      = "${DOCKERHUB_CREDS_USR}/devops-app"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --oneline'
            }
        }

        stage('Test') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                    pytest -v
                '''
            }
        }

        stage('Build & Push') {
            steps {
                sh '''
                    docker build -t "$IMAGE_NAME:$BUILD_NUMBER" -t "$IMAGE_NAME:latest" .
                    echo "$DOCKERHUB_CREDS_PSW" | docker login -u "$DOCKERHUB_CREDS_USR" --password-stdin
                    docker push "$IMAGE_NAME:$BUILD_NUMBER"
                    docker push "$IMAGE_NAME:latest"
                '''
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
        }
        success {
            echo "Pushed ${IMAGE_NAME}:${BUILD_NUMBER}"
        }
        failure {
            echo 'Pipeline failed - check the stage logs above.'
        }
    }
}
