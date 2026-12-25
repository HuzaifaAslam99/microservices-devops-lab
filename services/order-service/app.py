import os
from flask import Flask, jsonify, request
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)
REQUEST_COUNT = Counter("order_requests_total", "Total requests to order-service", ["endpoint"])

ORDERS = [
    {"id": 1, "item": "Laptop", "qty": 1, "user": "demo"},
    {"id": 2, "item": "Keyboard", "qty": 2, "user": "admin"},
]


@app.route("/health")
def health():
    REQUEST_COUNT.labels(endpoint="/health").inc()
    return jsonify({"status": "ok", "service": "order-service"})


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


@app.route("/orders", methods=["GET"])
def list_orders():
    REQUEST_COUNT.labels(endpoint="/orders").inc()
    return jsonify({"orders": ORDERS})


@app.route("/orders", methods=["POST"])
def create_order():
    REQUEST_COUNT.labels(endpoint="/orders").inc()
    data = request.get_json(silent=True) or {}
    new_order = {
        "id": len(ORDERS) + 1,
        "item": data.get("item", "Sample Item"),
        "qty": int(data.get("qty", 1)),
        "user": data.get("user", "demo"),
    }
    ORDERS.append(new_order)
    return jsonify(new_order), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5002)))
