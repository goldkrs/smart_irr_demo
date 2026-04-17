import logging

from backend.app import app


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
