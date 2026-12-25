from locust import HttpUser, task, between


class MicroservicesUser(HttpUser):
    wait_time = between(0.2, 0.8)

    @task(3)
    def view_home(self):
        self.client.get("/")

    @task(1)
    def check_health(self):
        self.client.get("/health")
