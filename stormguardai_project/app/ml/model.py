"""
StormGuardAI - Flood Risk Prediction Engine

Current:
    - Random Forest classifier
    - Checked-in model artifact loaded for predictions
    - Real weather values as prediction inputs

Future:
    - Historical flood/weather CSV dataset
    - Arduino/ESP32 sensor readings
    - Additional environmental features
    - Model versioning
    - Confidence score
    - Explainable risk factors

IMPORTANT:
The optional training fallback is synthetic. It is used only when training is
explicitly requested; model loading never trains a replacement automatically.
Do not describe the current model as trained on real historical flood events
until a real dataset is supplied.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split


# ============================================================
# PATHS
# ============================================================

MODEL_DIR = Path(__file__).resolve().parent

MODEL_PATH = MODEL_DIR / "stormguard_rf_model.joblib"

# Future real-data location
DATASET_PATH = MODEL_DIR / "flood_weather_dataset.csv"


# ============================================================
# MODEL INFORMATION
# ============================================================

MODEL_NAME = "StormGuardAI Random Forest"

MODEL_VERSION = "1.0.0"


# ============================================================
# CURRENT MODEL FEATURES
#
# These MUST remain compatible with your current
# dashboard/routes.py.
# ============================================================

FEATURES = [
    "temperature",
    "humidity",
    "rainfall",
    "wind_speed",
    "pressure",
]


# ============================================================
# PREDICTION RESULT
# ============================================================

@dataclass
class FloodPrediction:

    risk_percentage: float

    risk_level: str

    confidence: float

    recommendation: str

    model_name: str = MODEL_NAME

    model_version: str = MODEL_VERSION

    # Future explainability
    dominant_factor: str = "rainfall"


# ============================================================
# FLOOD RISK MODEL
# ============================================================

class FloodRiskModel:

    def __init__(
        self,
        model_path: Path = MODEL_PATH,
        dataset_path: Path = DATASET_PATH,
    ):

        self.model_path = model_path

        self.dataset_path = dataset_path

        self.model: Optional[
            RandomForestClassifier
        ] = None

        self.accuracy: Optional[float] = None

    # ========================================================
    # SYNTHETIC FALLBACK DATA
    #
    # This is ONLY a temporary fallback.
    #
    # Later:
    # flood_weather_dataset.csv
    # will replace this.
    # ========================================================

    def _make_synthetic_data(
        self,
        n: int = 5000,
    ) -> pd.DataFrame:

        rng = np.random.default_rng(42)

        temperature = (
            rng.normal(
                29,
                5,
                n,
            )
            .clip(10, 45)
        )

        humidity = (
            rng.normal(
                70,
                15,
                n,
            )
            .clip(20, 100)
        )

        rainfall = (
            rng.gamma(
                2.2,
                7.0,
                n,
            )
            .clip(0, 300)
        )

        wind_speed = (
            rng.normal(
                9,
                4,
                n,
            )
            .clip(0, 50)
        )

        pressure = (
            rng.normal(
                1008,
                10,
                n,
            )
            .clip(950, 1045)
        )

        # ----------------------------------------------------
        # Temporary environmental scoring rule
        # ----------------------------------------------------

        score = (

            rainfall * 0.45

            + humidity * 0.18

            - (pressure - 980) * 0.25

            + wind_speed * 0.12

            - (temperature - 26) * 0.05
        )

        # Add small variation so the classifier is not
        # learning a perfectly deterministic boundary.

        score += rng.normal(
            0,
            2.5,
            n,
        )

        risk = (
            score > 22
        ).astype(int)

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

    # ========================================================
    # LOAD REAL DATASET
    # ========================================================

    def _load_real_dataset(
        self,
    ) -> Optional[pd.DataFrame]:

        if not self.dataset_path.exists():

            return None

        try:

            df = pd.read_csv(
                self.dataset_path
            )

        except Exception as error:

            print(
                "StormGuardAI: Could not read dataset."
            )

            print(
                f"Dataset error: {error}"
            )

            return None

        required_columns = (
            FEATURES + ["risk"]
        )

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:

            print(
                "StormGuardAI: Dataset is missing columns:"
            )

            print(
                missing_columns
            )

            return None

        # Keep only the columns used by the model

        df = df[
            required_columns
        ].copy()

        # Convert everything to numeric

        for column in required_columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce",
            )

        # Remove invalid rows

        df = df.dropna()

        if len(df) < 100:

            print(
                "StormGuardAI: Dataset is too small."
            )

            return None

        return df

    # ========================================================
    # GET TRAINING DATA
    # ========================================================

    def _get_training_data(
        self,
    ) -> pd.DataFrame:

        real_dataset = (
            self._load_real_dataset()
        )

        if real_dataset is not None:

            print(
                "StormGuardAI: Using REAL dataset."
            )

            return real_dataset

        print(
            "StormGuardAI: Real dataset not found."
        )

        print(
            "Using temporary synthetic training data."
        )

        return self._make_synthetic_data()

    # ========================================================
    # TRAIN MODEL
    # ========================================================

    def train(self):

        print()
        print(
            "=============================================="
        )
        print(
            "       STORMGUARDAI AI MODEL TRAINING"
        )
        print(
            "=============================================="
        )

        df = self._get_training_data()

        # ----------------------------------------------------
        # Features
        # ----------------------------------------------------

        X = df[
            FEATURES
        ]

        # ----------------------------------------------------
        # Target
        # ----------------------------------------------------

        y = df[
            "risk"
        ]

        # Make sure target is integer

        y = y.astype(int)

        # ----------------------------------------------------
        # Train/test split
        # ----------------------------------------------------

        X_train, X_test, y_train, y_test = (
            train_test_split(

                X,

                y,

                test_size=0.20,

                random_state=42,

                stratify=y,
            )
        )

        # ----------------------------------------------------
        # Random Forest
        # ----------------------------------------------------

        self.model = (
            RandomForestClassifier(

                n_estimators=300,

                max_depth=14,

                min_samples_split=4,

                min_samples_leaf=2,

                random_state=42,

                class_weight="balanced",

                n_jobs=-1,
            )
        )

        # ----------------------------------------------------
        # Train
        # ----------------------------------------------------

        self.model.fit(
            X_train,
            y_train,
        )

        # ----------------------------------------------------
        # Evaluate
        # ----------------------------------------------------

        predictions = (
            self.model.predict(
                X_test
            )
        )

        self.accuracy = (
            accuracy_score(
                y_test,
                predictions,
            )
        )

        print(
            f"Model accuracy: "
            f"{self.accuracy * 100:.2f}%"
        )

        # ----------------------------------------------------
        # Save model
        # ----------------------------------------------------

        joblib.dump(
            self.model,
            self.model_path,
        )

        print(
            f"Model saved to: "
            f"{self.model_path}"
        )

        print(
            "=============================================="
        )
        print()

        return self.accuracy

    # ========================================================
    # LOAD MODEL
    # ========================================================

    def load(self):

        if self.model is not None:
            return self

        if self.model_path.exists():

            try:

                self.model = (
                    joblib.load(
                        self.model_path
                    )
                )

                print(
                    "StormGuardAI model loaded."
                )

                return self

            except Exception as error:
                raise RuntimeError(
                    "The saved flood-risk model could not be loaded."
                ) from error

        raise RuntimeError(
            "The flood-risk model file is missing. No prediction was generated."
        )

    # ========================================================
    # RISK LEVEL
    # ========================================================

    @staticmethod
    def _get_risk_level(
        risk_percentage: float,
    ) -> str:

        if risk_percentage < 30:

            return "Low"

        if risk_percentage < 60:

            return "Medium"

        if risk_percentage < 80:

            return "High"

        return "Critical"

    # ========================================================
    # RECOMMENDATION
    # ========================================================

    @staticmethod
    def _get_recommendation(
        risk_level: str,
    ) -> str:

        recommendations = {

            "Low":
                "Weather conditions appear stable. Continue normal activities and monitor updates.",

            "Medium":
                "Monitor weather conditions closely. Stay prepared for sudden changes in rainfall or water levels.",

            "High":
                "High flood risk detected. Avoid flood-prone areas and prepare for possible evacuation.",

            "Critical":
                "CRITICAL FLOOD RISK. Move to a safe elevated location and follow official emergency instructions.",
        }

        return recommendations.get(
            risk_level,
            "Continue monitoring environmental conditions.",
        )

    # ========================================================
    # DOMINANT RISK FACTOR
    # ========================================================

    @staticmethod
    def _get_dominant_factor(
        temperature: float,
        humidity: float,
        rainfall: float,
        wind_speed: float,
        pressure: float,
    ) -> str:

        factors = {

            "rainfall":
                max(rainfall, 0) / 300,

            "humidity":
                max(humidity - 50, 0) / 50,

            "wind":
                max(wind_speed, 0) / 50,

            "low_pressure":
                max(1013 - pressure, 0) / 63,

            "temperature":
                max(abs(temperature - 26), 0) / 20,
        }

        return max(
            factors,
            key=factors.get,
        )

    # ========================================================
    # PREDICT
    #
    # Compatible with your current routes.py:
    #
    # model.predict(
    #     temperature,
    #     humidity,
    #     rainfall,
    #     wind_speed,
    #     pressure
    # )
    # ========================================================

    def predict(
        self,
        temperature,
        humidity,
        rainfall,
        wind_speed,
        pressure,
    ) -> FloodPrediction:

        # ----------------------------------------------------
        # Load model if necessary
        # ----------------------------------------------------

        if self.model is None:

            self.load()

        # ----------------------------------------------------
        # Clean input
        # ----------------------------------------------------

        temperature = float(
            temperature
        )

        humidity = float(
            humidity
        )

        rainfall = float(
            rainfall
        )

        wind_speed = float(
            wind_speed
        )

        pressure = float(
            pressure
        )

        if not all(np.isfinite(value) for value in (
            temperature, humidity, rainfall, wind_speed, pressure
        )):
            raise ValueError("Weather measurements must be finite numbers.")

        # ----------------------------------------------------
        # Prevent impossible values
        # ----------------------------------------------------

        temperature = np.clip(
            temperature,
            -50,
            60,
        )

        humidity = np.clip(
            humidity,
            0,
            100,
        )

        rainfall = max(
            rainfall,
            0,
        )

        wind_speed = max(
            wind_speed,
            0,
        )

        pressure = np.clip(
            pressure,
            850,
            1100,
        )

        # ----------------------------------------------------
        # Prepare model input
        # ----------------------------------------------------

        X = pd.DataFrame(
            [
                {
                    "temperature":
                        temperature,

                    "humidity":
                        humidity,

                    "rainfall":
                        rainfall,

                    "wind_speed":
                        wind_speed,

                    "pressure":
                        pressure,
                }
            ]
        )

        X = X[
            FEATURES
        ]

        # ----------------------------------------------------
        # AI probability
        # ----------------------------------------------------

        probabilities = (
            self.model.predict_proba(X)[0]
        )

        # ----------------------------------------------------
        # Handle both binary classes safely
        # ----------------------------------------------------

        if len(probabilities) == 2:

            flood_probability = float(
                probabilities[1]
            )

        else:

            flood_probability = float(
                probabilities[0]
            )

        # ----------------------------------------------------
        # Percentage
        # ----------------------------------------------------

        risk_percentage = round(
            flood_probability * 100,
            2,
        )

        # ----------------------------------------------------
        # Risk level
        # ----------------------------------------------------

        risk_level = (
            self._get_risk_level(
                risk_percentage
            )
        )

        # ----------------------------------------------------
        # Confidence
        # ----------------------------------------------------

        confidence = round(
            float(
                max(probabilities)
            ) * 100,
            2,
        )

        # ----------------------------------------------------
        # Recommendation
        # ----------------------------------------------------

        recommendation = (
            self._get_recommendation(
                risk_level
            )
        )

        # ----------------------------------------------------
        # Dominant factor
        # ----------------------------------------------------

        dominant_factor = (
            self._get_dominant_factor(

                temperature,

                humidity,

                rainfall,

                wind_speed,

                pressure,
            )
        )

        # ----------------------------------------------------
        # Return result
        # ----------------------------------------------------

        return FloodPrediction(

            risk_percentage=
                risk_percentage,

            risk_level=
                risk_level,

            confidence=
                confidence,

            recommendation=
                recommendation,

            model_name=
                MODEL_NAME,

            model_version=
                MODEL_VERSION,

            dominant_factor=
                dominant_factor,
        )


# ============================================================
# GLOBAL MODEL INSTANCE
#
# Future Flask routes can import:
#
# from app.ml.model import flood_model
#
# ============================================================

flood_model = FloodRiskModel()


# ============================================================
# SIMPLE HELPER
#
# Future API / Flask / IoT routes can use this.
# ============================================================

def predict_flood_risk(
    temperature,
    humidity,
    rainfall,
    wind_speed,
    pressure,
):

    result = flood_model.predict(

        temperature=
            temperature,

        humidity=
            humidity,

        rainfall=
            rainfall,

        wind_speed=
            wind_speed,

        pressure=
            pressure,
    )

    return {

        "risk_percentage":
            result.risk_percentage,

        "risk_level":
            result.risk_level,

        "confidence":
            result.confidence,

        "recommendation":
            result.recommendation,

        "model_name":
            result.model_name,

        "model_version":
            result.model_version,

        "dominant_factor":
            result.dominant_factor,
    }
