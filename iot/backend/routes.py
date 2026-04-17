import logging

from flask import Blueprint, current_app, jsonify, request


api = Blueprint("api", __name__)
logger = logging.getLogger(__name__)


def get_services():
    return (
        current_app.config["storage_service"],
        current_app.config["model_service"],
        current_app.config["pump_service"],
    )


def validate_sensor_payload(payload):
    required_fields = ("soil", "temperature", "humidity")
    missing_fields = [field for field in required_fields if field not in payload]
    if missing_fields:
        return f"Missing required fields: {', '.join(missing_fields)}"

    for field in required_fields:
        try:
            float(payload[field])
        except (TypeError, ValueError):
            return f"Field '{field}' must be a number"

    return None


@api.route("/sensor", methods=["POST"])
def ingest_sensor_data():
    payload = request.get_json(silent=True) or {}
    error = validate_sensor_payload(payload)
    if error:
        return jsonify({"error": error}), 400

    storage_service, model_service, pump_service = get_services()

    soil = float(payload["soil"])
    temperature = float(payload["temperature"])
    humidity = float(payload["humidity"])
    analysis = model_service.analyze(soil, temperature, humidity)
    irrigation = analysis["prediction"]
    auto_irrigation = True
    pump_service.set_state("ON" if irrigation == 1 else "OFF", source="prediction")

    record = storage_service.add_sensor_record(
        soil=soil,
        temperature=temperature,
        humidity=humidity,
        irrigation=irrigation,
        pump_status=pump_service.get_state(),
    )

    logger.info(
        "Sensor data stored: soil=%s temperature=%s humidity=%s irrigation=%s pump=%s",
        soil,
        temperature,
        humidity,
        irrigation,
        pump_service.get_state(),
    )

    return (
        jsonify(
            {
                "message": "Sensor data processed successfully",
                "irrigation": irrigation,
                "pump_status": pump_service.get_state(),
                "auto_irrigation": auto_irrigation,
                "analysis": analysis,
                "record": record,
            }
        ),
        201,
    )


@api.route("/pump", methods=["POST"])
def update_pump():
    payload = request.get_json(silent=True) or {}
    action = str(payload.get("action", "")).upper()
    if action not in {"ON", "OFF"}:
        return jsonify({"error": "Action must be ON or OFF"}), 400

    _, _, pump_service = get_services()
    state = pump_service.set_state(action, source="manual")

    logger.info("Pump manually updated to %s", state)
    return jsonify({"message": "Pump state updated", "pump_status": state})


@api.route("/data", methods=["GET"])
def get_latest_data():
    storage_service, model_service, pump_service = get_services()
    latest_record = storage_service.get_latest_record()
    latest_analysis = None

    if latest_record:
        latest_analysis = model_service.analyze(
            latest_record["soil"],
            latest_record["temperature"],
            latest_record["humidity"],
        )

    return jsonify(
        {
            "latest": latest_record,
            "latest_analysis": latest_analysis,
            "pump_status": pump_service.get_state(),
            "auto_irrigation": storage_service.get_auto_irrigation(),
        }
    )


@api.route("/history", methods=["GET"])
def get_history():
    storage_service, _, _ = get_services()
    limit = current_app.config["HISTORY_LIMIT"]
    records = storage_service.get_recent_records(limit=limit)

    return jsonify({"count": len(records), "records": records})


@api.route("/auto", methods=["POST"])
def update_auto_irrigation():
    storage_service, _, _ = get_services()
    payload = request.get_json(silent=True) or {}

    if "enabled" not in payload:
        return jsonify({"error": "Field 'enabled' is required"}), 400

    enabled = bool(payload["enabled"])
    storage_service.set_auto_irrigation(enabled)
    logger.info("Auto irrigation updated to %s", enabled)

    return jsonify(
        {
            "message": "Auto irrigation updated",
            "auto_irrigation": enabled,
        }
    )
