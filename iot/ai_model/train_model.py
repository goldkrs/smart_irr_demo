from pathlib import Path
import pickle
from zipfile import ZipFile

import pandas as pd
from sklearn.tree import DecisionTreeClassifier


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model.pkl"
DATASET_PATH = BASE_DIR / "irrigation_dataset.csv"
ARCHIVE_PATH = Path(r"c:\Users\Hem\Downloads\archive.zip")


def build_dataset() -> pd.DataFrame:
    if not ARCHIVE_PATH.exists():
        raise FileNotFoundError(f"Dataset archive not found at {ARCHIVE_PATH}")

    with ZipFile(ARCHIVE_PATH) as archive:
        dataset = pd.read_csv(archive.open("data.csv"))

    dataset = dataset.rename(
        columns={
            "moisture": "soil_moisture",
            "temp": "temperature",
            "pump": "irrigation",
        }
    )[["soil_moisture", "temperature", "irrigation"]]

    dataset["humidity"] = 55.0
    dataset.to_csv(DATASET_PATH, index=False)
    return dataset


def train_and_save_model() -> DecisionTreeClassifier:
    dataset = build_dataset()
    features = dataset[["soil_moisture", "temperature", "humidity"]]
    target = dataset["irrigation"]

    model = DecisionTreeClassifier(max_depth=4, random_state=42)
    model.fit(features, target)

    with MODEL_PATH.open("wb") as model_file:
        pickle.dump(model, model_file)

    return model


if __name__ == "__main__":
    train_and_save_model()
    print(f"Model saved to {MODEL_PATH}")
