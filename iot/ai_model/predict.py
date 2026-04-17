from pathlib import Path
import pickle

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model.pkl"


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "model.pkl not found. Run ai_model/train_model.py to generate the trained model."
        )

    with MODEL_PATH.open("rb") as model_file:
        return pickle.load(model_file)


def predict_irrigation(soil, temp, humidity):
    model = load_model()
    input_frame = pd.DataFrame(
        [
            {
                "soil_moisture": soil,
                "temperature": temp,
                "humidity": humidity,
            }
        ]
    )
    prediction = model.predict(input_frame)[0]
    return int(prediction)
