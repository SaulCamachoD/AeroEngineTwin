"""Carga del dataset NASA C-MAPSS (FD001).

Centraliza lo que se decidió en notebooks/01_exploracion_fd001.ipynb para que
el servidor, el simulador y el modelo usen exactamente las mismas columnas y sensores.
"""

from pathlib import Path

import pandas as pd

# Ruta relativa a este archivo, no al directorio desde donde se ejecuta Python.
DATA_DIR = Path(__file__).resolve().parent / "data"

# Layout de los .txt (sin encabezado): 2 de identificación + 3 settings + 21 sensores.
ID_COLS = ["unit", "cycle"]
SETTING_COLS = [f"op_setting_{i}" for i in range(1, 4)]
SENSOR_COLS = [f"s{i}" for i in range(1, 22)]
COLUMNS = ID_COLS + SETTING_COLS + SENSOR_COLS

# Sensores que se envían a UE5, en el orden en que el aire recorre el motor.
# Todos suben con la degradación (ver la conclusión del notebook).
VIS_SENSORS = ["s15", "s2", "s3", "s11", "s4"]

# Entradas del modelo de RUL: los 14 sensores que varían en FD001.
# Los otros 7 son constantes (o casi) y no aportan información (ver el notebook 01).
MODEL_SENSORS = ["s2", "s3", "s4", "s7", "s8", "s9", "s11",
                "s12", "s13", "s14", "s15", "s17", "s20", "s21"]


# Ciclos que se promedian para suavizar el ruido de los sensores (la "tendencia").
ROLLING_WINDOW = 10


def add_rolling_features(df: pd.DataFrame, sensors: list[str] = MODEL_SENSORS,
                        window: int = ROLLING_WINDOW) -> pd.DataFrame:
    """Agrega por cada sensor su media móvil de los últimos `window` ciclos, motor por motor.

    Crea las columnas '<sensor>_mean' (p. ej. 's2_mean'). Supone que las filas de cada
    motor están ordenadas por ciclo. Devuelve una copia: no modifica el DataFrame original.
    """
    df = df.copy()
    for sensor in sensors:
        df[f"{sensor}_mean"] = df.groupby("unit")[sensor].transform(
            lambda x: x.rolling(window, min_periods=1).mean()
        )
    return df


def load_train(subset: str = "FD001") -> pd.DataFrame:
    """Carga el set de entrenamiento y agrega la columna RUL (ciclos hasta la falla)."""
    df = pd.read_csv(DATA_DIR / f"train_{subset}.txt", sep=r"\s+", header=None, names=COLUMNS)
    df["RUL"] = df.groupby("unit")["cycle"].transform("max") - df["cycle"]
    return df


def load_test(subset: str = "FD001") -> pd.DataFrame:
    """Carga el set de test (motores cortados antes de fallar) y agrega la columna RUL.

    RUL_<subset>.txt trae, por motor y en orden, el RUL real en su ÚLTIMO ciclo.
    El RUL de cada fila es: ciclos que faltan para ese último ciclo + RUL final.
    """
    df = pd.read_csv(DATA_DIR / f"test_{subset}.txt", sep=r"\s+", header=None, names=COLUMNS)
    final_rul = pd.read_csv(DATA_DIR / f"RUL_{subset}.txt", header=None, names=["RUL_end"])
    final_rul["unit"] = final_rul.index + 1   # la fila 0 es el motor 1, la fila 1 el motor 2...

    df = df.merge(final_rul, on="unit")
    df["RUL"] = df.groupby("unit")["cycle"].transform("max") - df["cycle"] + df["RUL_end"]
    return df.drop(columns="RUL_end")


def load_engine(unit: int, subset: str = "FD001") -> pd.DataFrame:
    """Devuelve la vida completa de un motor, ordenada por ciclo."""
    df = load_train(subset)
    engine = df[df["unit"] == unit].sort_values("cycle").reset_index(drop=True)
    if engine.empty:
        raise ValueError(f"El motor {unit} no existe en {subset}")
    return engine
