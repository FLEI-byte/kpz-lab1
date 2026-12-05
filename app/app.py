import os
import socket

from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def index():
    return jsonify(
        token=os.environ.get("KPZ_ECHO", ""),
        hostname=socket.gethostname(),
        cobalt=False,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5350)
