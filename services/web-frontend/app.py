import os
import requests
from flask import Flask, jsonify, render_template_string
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)
AUTH_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:5001")
ORDER_URL = os.getenv("ORDER_SERVICE_URL", "http://order-service:5002")
REQUEST_COUNT = Counter("web_requests_total", "Total requests to web-frontend", ["endpoint"])

INDEX_HTML = """<!doctype html>
<html>
<head><title>Microservices DevOps Lab</title></head>
<body>
  <h1>Microservices DevOps Lab</h1>
  <p id="status">System operational</p>
  <h2>Orders</h2>
  <ul id="orders">
    {% for o in orders %}
      <li>{{ o.item }} (x{{ o.qty }}) - {{ o.user }}</li>
    {% endfor %}
  </ul>
</body>
</html>
"""


@app.route("/health")
def health():
    REQUEST_COUNT.labels(endpoint="/health").inc()
    return jsonify({"status": "ok", "service": "web-frontend"})


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


@app.route("/")
def index():
    REQUEST_COUNT.labels(endpoint="/").inc()
    try:
        orders = requests.get(f"{ORDER_URL}/orders", timeout=2).json().get("orders", [])
    except Exception:
        orders = []
    return render_template_string(INDEX_HTML, orders=orders)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))
