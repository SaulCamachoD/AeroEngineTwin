"""Servidor WebSocket mínimo para AeroEngineTwin.

Paso 1 del MVP: comprobar la conexión enviando un mensaje JSON por segundo.
Más adelante este servidor enviará la telemetría de C-MAPSS a UE5.

Ejecutar (con el venv activo, desde BackEnd/):
    python ws_server.py

Probar con el cliente de línea de comandos de la librería:
    python -m websockets ws://localhost:8765
"""

import asyncio
import json
from websockets.exceptions import ConnectionClosed
from websockets.asyncio.server import ServerConnection, serve

HOST = "localhost"
PORT = 8765
SEND_INTERVAL_S = 1.0  # segundos entre mensajes


async def handler(websocket: ServerConnection) -> None:
    """Se ejecuta una vez por cada cliente que se conecta, en su propia tarea asíncrona."""
    print(f"Cliente conectado: {websocket.remote_address}")

    try:
        tick = 0
        while True:
            message = json.dumps({"tick": tick})
            await websocket.send(message)
            tick += 1
            await asyncio.sleep(SEND_INTERVAL_S)
    except ConnectionClosed:
        print(f"Cliente desconectado: {websocket.remote_address}")

async def main() -> None:
    # serve() abre el socket y llama a handler() por cada conexión nueva.
    # "async with" garantiza que el servidor se cierre bien al salir (como un using de C#).
    async with serve(handler, HOST, PORT) as server:
        print(f"Servidor WebSocket escuchando en ws://{HOST}:{PORT}")
        await server.serve_forever()

        


if __name__ == "__main__":
    asyncio.run(main())
