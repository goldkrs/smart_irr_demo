from pathlib import Path
import pickle

import pandas as pd


class ModelService:
    def __init__(self, model_path):
        self.model_path = Path(model_path)
        self.model = self._load_model()

    def _load_model(self):
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Trained model not found at {self.model_path}. "
                "Run ai_model/train_model.py to generate model.pkl."
            )

        with self.model_path.open("rb") as model_file:
            return pickle.load(model_file)

    def predict(self, soil, temperature, humidity):
        return self.analyze(soil, temperature, humidity)["prediction"]

    def analyze(self, soil, temperature, humidity):
        input_frame = pd.DataFrame(
            [
                {
                    "soil_moisture": soil,
                    "temperature": temperature,
                    "humidity": humidity,
                }
            ]
        )
        prediction = int(self.model.predict(input_frame)[0])

        if hasattr(self.model, "predict_proba"):
            probabilities = self.model.predict_proba(input_frame)[0]
            confidence = float(max(probabilities))
        else:
            confidence = 0.75

        risk_level = self._risk_level(soil, temperature, humidity)
        water_amount_liters = self._water_amount_liters(soil, temperature, humidity, prediction)

        return {
            "prediction": prediction,
            "prediction_label": "Irrigation Required" if prediction == 1 else "Irrigation Not Needed",
            "confidence": round(confidence, 2),
            "risk_level": risk_level,
            "water_amount_liters": water_amount_liters,
            "chatbot_analysis": self._build_explanation(
                soil=soil,
                temperature=temperature,
                humidity=humidity,
                prediction=prediction,
                risk_level=risk_level,
                water_amount_liters=water_amount_liters,
            ),
        }

    def _risk_level(self, soil, temperature, humidity):
        if soil >= 850 or (soil >= 700 and temperature >= 32):
            return "High"
        if soil >= 500 or temperature >= 30 or humidity <= 40:
            return "Medium"
        return "Low"

    def _water_amount_liters(self, soil, temperature, humidity, prediction):
        if prediction == 0:
            return 0.0

        moisture_excess = max(0, float(soil) - 500)
        heat_factor = max(0, float(temperature) - 26) * 0.35
        dryness_factor = max(0, 50 - float(humidity)) * 0.12
        liters = 1.0 + (moisture_excess / 120) + heat_factor + dryness_factor
        return round(min(liters, 8.0), 1)

    def _build_explanation(
        self,
        soil,
        temperature,
        humidity,
        prediction,
        risk_level,
        water_amount_liters,
    ):
        if prediction == 1:
            return (
                f"Soil moisture reading is high at {soil:.0f}, temperature is {temperature:.1f} C, "
                f"and humidity is {humidity:.1f}%. The field shows {risk_level.lower()} irrigation demand, "
                f"so irrigation is recommended now. Estimated water requirement: {water_amount_liters:.1f} L."
            )

        return (
            f"Soil moisture reading is stable at {soil:.0f}, temperature is {temperature:.1f} C, "
            f"and humidity is {humidity:.1f}%. Current risk is {risk_level.lower()}, so irrigation can be "
            "deferred while continuing to monitor conditions."
        )
