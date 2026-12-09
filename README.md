# AeroEngineTwin

Digital twin of a turbofan engine fleet with predictive maintenance, built with **Unreal Engine 5 (C++)** and **Python**, using the NASA C-MAPSS run-to-failure dataset.

<!-- Demo: add a GIF of the engine changing color here, e.g. docs/demo.gif -->

## Why this project

I spent 10 years working as an aircraft maintenance technician for a major airline before transitioning into real-time 3D development using Unreal Engine and C++ a shift supported by my background in mechatronics engineering. During my time in the industry, I saw that engine condition data was often buried in trend reports that were hard to read on the hangar floor. This project bridges both worlds: it estimates the remaining useful life of each engine based on sensor data and visualizes it through a real-time 3D "digital twin." This allows technicians to anticipate deterioration and plan predictive maintenance, rather than relying solely on fixed service intervals.

## What it does (Phase 1: visual MVP)

A Python server replays the life of a real C-MAPSS engine, one flight cycle per message, and streams it over WebSocket. Unreal Engine receives the telemetry and colors the 3D engine from green (healthy) to red (failure).

```mermaid
flowchart LR
    A[NASA C-MAPSS<br/>train_FD001.txt] --> B[cmapss.py<br/>load + RUL]
    B --> C[ws_server.py<br/>JSON per cycle]
    C -- WebSocket --> D[UTelemetrySubsystem<br/>parse JSON]
    D -- OnTelemetryReceived --> E[ATurboFanActor<br/>SetHealth → color]
```

### Telemetry contract

Each WebSocket message is one flight cycle of one engine:

```json
{"unit": 1, "cycle": 42, "health": 0.785, "sensors": {"s15": 8.41, "s2": 642.12, "s3": 1584.66, "s11": 47.49, "s4": 1401.38}}
```

| Field | Meaning |
|---|---|
| `unit` | Engine number in C-MAPSS |
| `cycle` | Current flight cycle |
| `health` | 1 = healthy, 0 = failure. Phase 1: `RUL / initial RUL`. Phase 2: model prediction |
| `sensors` | Raw values of the 5 visualized sensors |

### Sensor selection

From the 21 sensors of FD001, 14 vary over the engine's life (inputs for the Phase 2 model) and 5 were chosen for the 3D view, one per engine section, all rising with degradation:

| Sensor | Parameter | Section |
|---|---|---|
| s15 | BPR (bypass ratio) | Fan / bypass |
| s2 | T24 (LPC outlet temperature) | Low-pressure compressor |
| s3 | T30 (HPC outlet temperature) | High-pressure compressor |
| s11 | Ps30 (HPC outlet static pressure) | High-pressure compressor |
| s4 | T50 (LPT outlet temperature ≈ EGT) | Turbine / exhaust |

The full analysis is in [`BackEnd/notebooks/01_exploracion_fd001.ipynb`](BackEnd/notebooks/01_exploracion_fd001.ipynb).

## Tech stack

- **Unreal Engine 5.8, C++**: `UGameInstanceSubsystem` as the single owner of the WebSocket connection, dynamic multicast delegates, `FJsonObjectConverter`, dynamic material instances.
- **Python 3.14**: pandas, matplotlib, Jupyter, `websockets` (asyncio).
- **Git LFS** for Unreal binary assets (`.uasset`, `.umap`, `.fbx`).

## Getting started

### Requirements

- Windows, Unreal Engine 5.8 and Visual Studio 2022 (or Rider) with the C++ game development workload
- Python 3.14
- [Git LFS](https://git-lfs.com/) (install it before cloning, so the Unreal assets download correctly)

### 1. Get the data

The dataset is not included in the repository. Download **C-MAPSS** ("CMAPSS Jet Engine Simulated Data") from the [NASA Open Data Portal](https://data.nasa.gov/) and copy these files to `BackEnd/data/`:

```
BackEnd/data/train_FD001.txt
BackEnd/data/test_FD001.txt
BackEnd/data/RUL_FD001.txt
```

### 2. Run the telemetry server

```powershell
cd BackEnd
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python ws_server.py
```

The server listens on `ws://localhost:8765`. To check it without Unreal: `python -m websockets ws://localhost:8765`.

### 3. Run the Unreal project

1. Right-click `UnrealEngine/AeroEngineTwin/AeroEngineTwin.uproject` → **Generate Visual Studio project files**.
2. Build the `AeroEngineTwinEditor` target (Development Editor, Win64).
3. Open the project and press **Play** with the server running. The engine turns from green to red as it approaches failure.

The server URL can be changed in `Config/DefaultGame.ini` without recompiling:

```ini
[/Script/AeroEngineTwin.TelemetrySubsystem]
ServerUrl=ws://localhost:8765
```

## Repository structure

```
BackEnd/                     Python
├── cmapss.py                dataset loading, RUL, sensor selection
├── ws_server.py             WebSocket telemetry server
├── notebooks/               exploratory analysis
└── data/                    C-MAPSS files (not versioned)
UnrealEngine/AeroEngineTwin/ Unreal Engine 5.8 C++ project
└── Source/AeroEngineTwin/
    ├── TelemetrySubsystem   WebSocket client + JSON parsing
    ├── EngineTelemetry      telemetry struct (mirror of the JSON)
    └── TurboFanActor        3D engine, health → color
```

## Roadmap

- [x] **Phase 1, visual MVP:** engine in UE5 colored by C-MAPSS data streamed from Python
- [ ] **Phase 2, predictive AI:** remaining useful life (RUL) model and anomaly detection, with alerts in UE5
- [ ] **Phase 3, assistant:** LLM agent with tool calling over the telemetry and RAG over a maintenance manual, generating work orders
- [ ] **Phase 4, product:** fleet view, fault injection panel and cloud deployment with Pixel Streaming

## Dataset

A. Saxena, K. Goebel, D. Simon and N. Eklund, "Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation", *International Conference on Prognostics and Health Management (PHM08)*, 2008. NASA Ames Prognostics Center of Excellence.
