from flask import Flask, send_from_directory

from .config import Config
from .routes import api
from .services.model_service import ModelService
from .services.pump_service import PumpService
from .services.storage import StorageService


def create_app():
    frontend_dir = str(Config.FRONTEND_DIR)
    app = Flask(__name__, static_folder=frontend_dir, static_url_path="")
    app.config.from_object(Config)

    storage_service = StorageService(app.config["DATABASE_PATH"])
    model_service = ModelService(app.config["MODEL_PATH"])
    pump_service = PumpService(storage_service)

    app.config["storage_service"] = storage_service
    app.config["model_service"] = model_service
    app.config["pump_service"] = pump_service

    app.register_blueprint(api, url_prefix="/api")

    @app.route("/")
    def index():
        return send_from_directory(frontend_dir, "index.html")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
