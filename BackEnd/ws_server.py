"""Servidor WebSocket de AeroEngineTwin.

Paso 2 del MVP: reproduce la vida de un motor de C-MAPSS (FD001), un ciclo por
mensaje, y envía a UE5 los sensores de VIS_SENSORS y una salud entre 0 y 1.

Ejecutar (con el venv activo, desde BackEnd/):
    python ws_server.py

Probar con el cliente de línea de comandos de la librería:
    python -m websockets ws://localhost:8765
"""

import asyncio
import functools
import json

import pandas as pd
from websockets.asyncio.server import ServerConnection, serve
from websockets.exceptions import ConnectionClosed

from cmapss import VIS_SENSORS, load_engine

HOST = "localhost"
PORT = 8765
SEND_INTERVAL_S = 1.0  # segundos entre mensajes (1 mensaje = 1 ciclo de vuelo)
UNIT_ID = 1            # motor de FD001 que se reproduce


def build_message(row: pd.Series, initial_rul: int) -> dict:
    """Convierte un ciclo del motor en el mensaje que recibe UE5.

    Contrato del JSON (UE5 lo parsea, cambiarlo obliga a tocar el C++):
        {"unit": int, "cycle": int, "health": float 0..1, "sensors": {"s15": float, ...}}
    """
    health = float(row["RUL"]) / initial_rul  # normalizado a 0..1
    sensors = {s: round(float(row[s]), 4) for s in VIS_SENSORS}
    return {
        "unit": int(row["unit"]),
        "cycle": int(row["cycle"]),
        "health": round(health, 4),  # normalizado a 0..1
        "sensors": sensors,
    }


async def handler(websocket: ServerConnection, engine: pd.DataFrame) -> None:
    """Se ejecuta una vez por cada cliente: le reproduce la vida del motor en bucle."""
    print(f"Cliente conectado: {websocket.remote_address}")
    initial_rul = int(engine["RUL"].iloc[0])

    try:
        while True:  # al llegar a la falla vuelve a empezar: útil para demos
            for _, row in engine.iterrows():
                message = build_message(row, initial_rul)
                await websocket.send(json.dumps(message))
                await asyncio.sleep(SEND_INTERVAL_S)
    except ConnectionClosed:
        print(f"Cliente desconectado: {websocket.remote_address}")


async def main() -> None:
    # Los datos se cargan una sola vez al arrancar, no en cada conexión.
    engine = load_engine(UNIT_ID)
    print(f"Motor {UNIT_ID} cargado: {len(engine)} ciclos")

    # serve() llama a handler(websocket); partial "fija" el segundo argumento (engine),
    # igual que std::bind en C++ o una lambda que captura una variable en C#.
    async with serve(functools.partial(handler, engine=engine), HOST, PORT) as server:
        print(f"Servidor WebSocket escuchando en ws://{HOST}:{PORT}")
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
