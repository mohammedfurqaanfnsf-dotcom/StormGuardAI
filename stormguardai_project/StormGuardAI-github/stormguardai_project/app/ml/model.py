from dataclasses import dataclass
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

MODEL_DIR = Path(__file__).resolve().parent
MODEL_PATH = MODEL_DIR / "stormguard_rf_model.joblib"

FEATURES = ["temperature", "humidity", "rainfall", "wind_speed", "pressure"]

@dataclass
class FloodPrediction:
    risk_percentage: float
    risk_level: str

class FloodRiskModel:
    def __init__(self, model_path: Path = MODEL_PATH):
        self.model_path = model_path
        self.model = None

    def _make_synthetic_data(self, n: int = 2000) -> pd.DataFrame:
        rng = np.random.default_rng(42)
        temperature = rng.normal(29, 5, n).clip(10, 45)
        humidity = rng.normal(70, 15, n).clip(20, 100)
        rainfall = rng.gamma(2.2, 7.0, n).clip(0, 300)
        wind_speed = rng.normal(9, 4, n).clip(0, 50)
        pressure = rng.normal(1008, 10, n).clip(950, 1045)

        score = (
            (rainfall * 0.45)
            + (humidity * 0.18)
            - (pressure - 980) * 0.25
            + (wind_speed * 0.12)
            - (temperature - 26) * 0.05
        )
        risk = (score > 22).astype(int)
        return pd.DataFrame(
            {
                "temperature": temperature,
                "humidity": humidity,
                "rainfall": rainfall,
                "wind_speed": wind_speed,
                "pressure": pressure,
                "risk": risk,
            }
        )

    def train(self):
        df = self._make_synthetic_data()
        X = df[FEATURES]
        y = df["risk"]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        self.model = RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            class_weight="balanced",
        )
        self.model.fit(X_train, y_train)
        preds = self.model.predict(X_test)
        acc = accuracy_score(y_test, preds)
        joblib.dump(self.model, self.model_path)
        return acc

    def load(self):
        if self.model_path.exists():
            self.model = joblib.load(self.model_path)
        else:
            self.train()
        return self

    def predict(self, temperature, humidity, rainfall, wind_speed, pressure) -> FloodPrediction:
        if self.model is None:
            self.load()
        X = pd.DataFrame([{
            "temperature": temperature,
            "humidity": humidity,
            "rainfall": rainfall,
            "wind_speed": wind_speed,
            "pressure": pressure,
        }])[FEATURES]
        proba = float(self.model.predict_proba(X)[0][1])
        risk_percentage = round(proba * 100, 2)
        if risk_percentage < 40:
            risk_level = "Low"
        elif risk_percentage < 70:
            risk_level = "Medium"
        else:
            risk_level = "High"
        return FloodPrediction(risk_percentage=risk_percentage, risk_level=risk_level)
