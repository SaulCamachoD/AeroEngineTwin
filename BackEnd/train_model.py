"""Entrena el modelo final de RUL y lo guarda en models/rul_model.joblib.

Reproduce, como script, la decisión tomada en notebooks/02_modelo_rul.ipynb:
Random Forest (100 árboles, min_samples_leaf=50) con los 14 sensores y sus medias
móviles, entrenado con los 100 motores de FD001 y el RUL recortado a 125.

Ejecutar (con el venv activo, desde BackEnd/):
    python train_model.py
"""

from pathlib import Path

import joblib
from sklearn.ensemble import RandomForestRegressor

from cmapss import MODEL_SENSORS, ROLLING_WINDOW, add_rolling_features, load_train

MODEL_PATH = Path(__file__).resolve().parent / "models" / "rul_model.joblib"

RUL_CAP = 125       # tope del RUL: por encima, el motor se considera sano
RANDOM_SEED = 42
FEATURES = MODEL_SENSORS + [f"{s}_mean" for s in MODEL_SENSORS]


def train() -> RandomForestRegressor:
    """Entrena el Random Forest con todos los motores de entrenamiento."""
    df = add_rolling_features(load_train("FD001"))
    y = df["RUL"].clip(upper=RUL_CAP)

    model = RandomForestRegressor(n_estimators=100, min_samples_leaf=50,
                                  random_state=RANDOM_SEED, n_jobs=-1)
    model.fit(df[FEATURES], y)
    return model


def main() -> None:
    model = train()
    MODEL_PATH.parent.mkdir(exist_ok=True)   # crea models/ si no existe

    bundle = {"model": model, "features": FEATURES,"rul_cap": RUL_CAP, "rolling_window": ROLLING_WINDOW}
    joblib.dump(bundle, MODEL_PATH)

    print(f"Modelo guardado en {MODEL_PATH}")


if __name__ == "__main__":
    main()
