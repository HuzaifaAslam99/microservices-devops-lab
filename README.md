# Microservices DevOps Lab (CSC336)

1. Replace `YOUR_DOCKERHUB_USERNAME` in `Jenkinsfile` and `k8s/*.yaml`.
2. Push this repo to GitHub and configure the webhook pointing to Jenkins.
3. Configure Jenkins credentials: `dockerhub-creds` (username/password) and `kubeconfig-minikube` (secret file).
4. Local smoke test: `docker compose up --build`
5. Load test: `locust -f load-tests/locustfile.py --host http://<MINIKUBE_IP>:30080`
