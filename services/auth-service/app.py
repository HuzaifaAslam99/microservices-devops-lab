import os
from flask import Flask, jsonify, request
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)
REQUEST_COUNT = Counter("auth_requests_total", "Total requests to auth-service", ["endpoint"])

USERS = {"admin": "admin123", "demo": "demo123"}


@app.route("/health")
def health():
    REQUEST_COUNT.labels(endpoint="/health").inc()
    return jsonify({"status": "ok", "service": "auth-service"})


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


@app.route("/login", methods=["POST"])
def login():
    REQUEST_COUNT.labels(endpoint="/login").inc()
    data = request.get_json(silent=True) or {}
    username = data.get("username", "")
    password = data.get("password", "")
    if USERS.get(username) == password:
        return jsonify({"authenticated": True, "user": username}), 200
    return jsonify({"authenticated": False, "error": "Invalid credentials"}), 401


@app.route("/verify")
def verify():
    REQUEST_COUNT.labels(endpoint="/verify").inc()
    user = request.args.get("user", "")
    return jsonify({"valid": user in USERS, "user": user})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5001)))
