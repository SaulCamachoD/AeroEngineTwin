"""Servidor WebSocket de AeroEngineTwin.

Reproduce la vida de un motor de C-MAPSS (FD001), un ciclo por mensaje, y envía
a UE5 los sensores de VIS_SENSORS y una salud entre 0 y 1 PREDICHA por el modelo
de RUL (no el RUL real del dataset).

Ejecutar (con el venv activo, desde BackEnd/):
    python train_model.py   # solo la primera vez: genera models/rul_model.joblib
    python ws_server.py

Probar con el cliente de línea de comandos de la librería:
    python -m websockets ws://localhost:8765
"""

import asyncio
import functools
import json

import joblib
import pandas as pd
from websockets.asyncio.server import ServerConnection, serve
from websockets.exceptions import ConnectionClosed

from cmapss import VIS_SENSORS, add_rolling_features, load_engine
from train_model import MODEL_PATH

HOST = "localhost"
PORT = 8765
SEND_INTERVAL_S = 1.0  # segundos entre mensajes (1 mensaje = 1 ciclo de vuelo)
UNIT_ID = 1            # motor de FD001 que se reproduce


def predict_health(row: pd.Series, bundle: dict) -> float:
    """Predice la salud (0..1) de un ciclo a partir de sus sensores y medias móviles."""
    x = row[bundle["features"]].to_frame().T             # DataFrame de 1 fila, con las columnas que el modelo espera
    rul = bundle["model"].predict(x)[0]                  # predice el RUL (ciclos hasta la falla)
    health = rul / bundle["rul_cap"]                     # normaliza a 0..1
    return max(0.0, min(1.0, health))                    # asegura que esté en 0..1, por si el modelo predice un RUL negativo o muy grande


def build_message(row: pd.Series, bundle: dict) -> dict:
    """Convierte un ciclo del motor en el mensaje que recibe UE5.

    Contrato del JSON (UE5 lo parsea, cambiarlo obliga a tocar el C++):
        {"unit": int, "cycle": int, "health": float 0..1, "sensors": {"s15": float, ...}}
    """
    health = predict_health(row, bundle)
    sensors = {s: round(float(row[s]), 4) for s in VIS_SENSORS}
    return {
        "unit": int(row["unit"]),
        "cycle": int(row["cycle"]),
        "health": round(health, 4),
        "sensors": sensors,
    }


async def handler(websocket: ServerConnection, engine: pd.DataFrame, bundle: dict) -> None:
    """Se ejecuta una vez por cada cliente: le reproduce la vida del motor en bucle."""
    print(f"Cliente conectado: {websocket.remote_address}")

    try:
        while True:  # al llegar a la falla vuelve a empezar: útil para demos
            for _, row in engine.iterrows():
                message = build_message(row, bundle)
                await websocket.send(json.dumps(message))
                await asyncio.sleep(SEND_INTERVAL_S)
    except ConnectionClosed:
        print(f"Cliente desconectado: {websocket.remote_address}")


async def main() -> None:
    # Los datos se cargan una sola vez al arrancar, no en cada conexión.
    bundle = joblib.load(MODEL_PATH)
    print(f"Modelo cargado: {MODEL_PATH.name} ({len(bundle['features'])} entradas)")

    # Las medias móviles solo miran ciclos pasados, así que calcularlas una vez para toda
    # la vida del motor da el mismo valor que calcularlas en vivo ciclo a ciclo.
    engine = add_rolling_features(load_engine(UNIT_ID), window=bundle["rolling_window"])
    print(f"Motor {UNIT_ID} cargado: {len(engine)} ciclos")

    # serve() llama a handler(websocket); partial "fija" los demás argumentos (engine, bundle),
    # igual que std::bind en C++ o una lambda que captura variables en C#.
    handler_with_data = functools.partial(handler, engine=engine, bundle=bundle)
    async with serve(handler_with_data, HOST, PORT) as server:
        print(f"Servidor WebSocket escuchando en ws://{HOST}:{PORT}")
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
