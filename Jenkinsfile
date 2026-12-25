pipeline {
  agent any

  parameters {
    booleanParam(name: 'SKIP_CLEANUP', defaultValue: false, description: 'Skip Stage 8 cleanup to keep cluster & monitoring alive for verification')
    string(name: 'CLEANUP_DELAY', defaultValue: '300', description: 'Delay in seconds before cleanup starts')
  }

  environment {
    DOCKERHUB_USER = 'huzaifaaslam'
    IMAGE_TAG      = "${BUILD_NUMBER}-${GIT_COMMIT?.take(7) ?: 'latest'}"
    K8S_NS         = 'microservices-lab'
    APP_URL        = 'http://localhost:30080'
  }

  options {
    timestamps()
    disableConcurrentBuilds()
  }

  stages {
    stage('1. Code Fetch') {
      steps {
        checkout scm
        sh '''
          echo "=== Repository Info ==="
          echo "Repo:   $(git config --get remote.origin.url)"
          echo "Branch: $(git rev-parse --abbrev-ref HEAD)"
          echo "Commit: $(git rev-parse HEAD)"
          git status --short
        '''
      }
    }

    stage('2. Code Build') {
      parallel {
        stage('Build auth-service') {
          agent { docker { image 'python:3.11-slim'; reuseNode true } }
          steps {
            sh 'cd services/auth-service && pip install --no-cache-dir -r requirements.txt && python -m compileall -q .'
          }
        }
        stage('Build order-service') {
          agent { docker { image 'python:3.11-slim'; reuseNode true } }
          steps {
            sh 'cd services/order-service && pip install --no-cache-dir -r requirements.txt && python -m compileall -q .'
          }
        }
        stage('Build web-frontend') {
          agent { docker { image 'python:3.11-slim'; reuseNode true } }
          steps {
            sh 'cd services/web-frontend && pip install --no-cache-dir -r requirements.txt && python -m compileall -q .'
          }
        }
      }
    }

    stage('3. Code Unit Testing') {
      steps {
        sh '''
          mkdir -p reports/unit
          pytest services/auth-service/tests --junitxml=reports/unit/auth.xml
          pytest services/order-service/tests --junitxml=reports/unit/order.xml
          pytest services/web-frontend/tests --junitxml=reports/unit/web.xml
        '''
      }
      post {
        always {
          junit 'reports/unit/*.xml'
        }
      }
    }

    stage('4. Docker Image Creation & Push') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
          sh '''
            echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin

            for svc in auth-service order-service web-frontend; do
              IMG="${DH_USER}/${svc}:${IMAGE_TAG}"
              LATEST="${DH_USER}/${svc}:latest"
              docker build -t "$IMG" -t "$LATEST" "services/${svc}"
              docker push "$IMG"
              docker push "$LATEST"
            done
          '''
        }
      }
    }

    stage('5. Functional Testing (Selenium)') {
      steps {
        sh '''
          mkdir -p reports/selenium screenshots
          APP_URL=${APP_URL} SCREENSHOT_DIR=screenshots \
            pytest tests/selenium --junitxml=reports/selenium/results.xml --html=reports/selenium/report.html --self-contained-html
        '''
      }
      post {
        always {
          junit 'reports/selenium/results.xml'
          archiveArtifacts artifacts: 'screenshots/*.png,reports/selenium/*', allowEmptyArchive: true
        }
      }
    }

    stage('6. Kubernetes Deployment') {
      steps {
        withCredentials([file(credentialsId: 'kubeconfig-minikube', variable: 'KUBECONFIG')]) {
          sh '''
            kubectl create namespace ${K8S_NS} --dry-run=client -o yaml | kubectl apply -f -
            kubectl apply -n ${K8S_NS} -f k8s/db-pv-pvc.yaml -f k8s/postgres.yaml
            kubectl apply -n ${K8S_NS} -f k8s/auth-deployment.yaml -f k8s/order-deployment.yaml -f k8s/web-deployment.yaml -f k8s/hpa.yaml

            kubectl -n ${K8S_NS} set image deployment/auth-service auth-service=${DOCKERHUB_USER}/auth-service:${IMAGE_TAG}
            kubectl -n ${K8S_NS} set image deployment/order-service order-service=${DOCKERHUB_USER}/order-service:${IMAGE_TAG}
            kubectl -n ${K8S_NS} set image deployment/web-frontend web-frontend=${DOCKERHUB_USER}/web-frontend:${IMAGE_TAG}

            kubectl -n ${K8S_NS} rollout status deployment/auth-service --timeout=180s
            kubectl -n ${K8S_NS} rollout status deployment/order-service --timeout=180s
            kubectl -n ${K8S_NS} rollout status deployment/web-frontend --timeout=180s

            kubectl -n ${K8S_NS} get pods,svc,hpa
          '''
        }
      }
    }

    stage('7. Prometheus & Grafana Monitoring') {
      steps {
        withCredentials([file(credentialsId: 'kubeconfig-minikube', variable: 'KUBECONFIG')]) {
          sh '''
            kubectl -n monitoring get pods,svc
            echo "Run Locust/JMeter against ${APP_URL} and capture Grafana + HPA snapshots."
          '''
        }
      }
    }
  }

  post {
    always {
      stage('8. Cleanup') {
        steps {
          script {
            if (params.SKIP_CLEANUP) {
              echo "Skipping cleanup per parameter."
              return
            }
          }
          sh '''
            echo "Waiting ${CLEANUP_DELAY}s before cleanup..."
            sleep ${CLEANUP_DELAY}
            docker compose down -v 2>/dev/null || true
            docker rm -f $(docker ps -aq) 2>/dev/null || true
            docker image prune -af || true
          '''
          withCredentials([file(credentialsId: 'kubeconfig-minikube', variable: 'KUBECONFIG')]) {
            sh '''
              kubectl delete namespace ${K8S_NS} --ignore-not-found=true
              # Uncomment to also remove Prometheus/Grafana monitoring stack:
              # helm uninstall kube-prometheus-stack -n monitoring || true
            '''
          }
        }
      }
    }
  }
}


