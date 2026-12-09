# AeroEngineTwin

Digital twin of a turbofan engine fleet with predictive maintenance, built with **Unreal Engine 5 (C++)** and **Python**, using the NASA C-MAPSS run-to-failure dataset.

<!-- Demo: add a GIF of the engine changing color here, e.g. docs/demo.gif -->

## Why this project

I spent 10 years working as an aircraft maintenance technician for a major airline before transitioning into real-time 3D development using Unreal Engine and C++, a shift supported by my background in mechatronics engineering. During my time in the industry, I saw that engine condition data was often buried in trend reports that were hard to read on the hangar floor. This project bridges both worlds: it estimates the remaining useful life of each engine based on sensor data and visualizes it through a real-time 3D "digital twin." This allows technicians to anticipate deterioration and plan predictive maintenance, rather than relying solely on fixed service intervals.

## What it does

A Python server replays the life of a real C-MAPSS engine, one flight cycle per message. For each cycle, a machine learning model **predicts the remaining useful life (RUL)** from the sensor readings, and the server streams it over WebSocket as a health value. Unreal Engine receives the telemetry and colors the 3D engine from green (healthy) to red (failure).

```mermaid
flowchart LR
    A[NASA C-MAPSS<br/>train_FD001.txt] --> B[cmapss.py<br/>load + rolling means]
    M[models/rul_model.joblib<br/>Random Forest] --> C
    B --> C[ws_server.py<br/>predict RUL → JSON per cycle]
    C -- WebSocket --> D[UTelemetrySubsystem<br/>parse JSON]
    D -- OnTelemetryReceived --> E[ATurboFanActor<br/>SetHealth → color]
```

### RUL model

| Model | Validation RMSE (cycles) |
|---|---|
| Constant (training mean) | 41.6 |
| Linear regression | 21.6 |
| Linear regression + rolling means | 21.4 |
| **Random Forest + rolling means** | **18.1** |

- **Target:** RUL capped at 125 cycles (piecewise linear): early in life, a healthy engine gives no signal of when it will fail.
- **Validation:** split **by engine**, not by row, to avoid leakage between cycles of the same engine.
- **Features:** the 14 informative sensors plus their 10-cycle rolling means, computed per engine. The same function (`cmapss.add_rolling_features`) is used in training and in the live server, to avoid training/serving skew.
- **Official NASA test set (FD001):** RMSE **19.6** cycles, PHM08 score **1727**. Five engines with late predictions account for 76% of that score, which is the next thing to improve.

The full analysis is in [`BackEnd/notebooks/02_modelo_rul.ipynb`](BackEnd/notebooks/02_modelo_rul.ipynb).

### Telemetry contract

Each WebSocket message is one flight cycle of one engine:

```json
{"unit": 1, "cycle": 42, "health": 0.785, "sensors": {"s15": 8.41, "s2": 642.12, "s3": 1584.66, "s11": 47.49, "s4": 1401.38}}
```

| Field | Meaning |
|---|---|
| `unit` | Engine number in C-MAPSS |
| `cycle` | Current flight cycle |
| `health` | 1 = healthy, 0 = failure: predicted RUL / 125, clamped to 0..1 |
| `sensors` | Raw values of the 5 visualized sensors |

### Sensor selection

From the 21 sensors of FD001, 14 vary over the engine's life (inputs for the RUL model) and 5 were chosen for the 3D view, one per engine section, all rising with degradation:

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
- **Python 3.14**: pandas, NumPy, scikit-learn, joblib, matplotlib, Jupyter, `websockets` (asyncio).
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

### 2. Train the model and run the telemetry server

```powershell
cd BackEnd
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python train_model.py   # once: creates models/rul_model.joblib (not versioned)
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
├── cmapss.py                dataset loading, RUL, sensor selection, rolling means
├── train_model.py           trains the RUL model and saves it to models/
├── ws_server.py             WebSocket telemetry server (live RUL prediction)
├── notebooks/               data exploration (01) and RUL model (02)
├── data/                    C-MAPSS files (not versioned)
└── models/                  trained model (generated, not versioned)
UnrealEngine/AeroEngineTwin/ Unreal Engine 5.8 C++ project
└── Source/AeroEngineTwin/
    ├── TelemetrySubsystem   WebSocket client + JSON parsing
    ├── EngineTelemetry      telemetry struct (mirror of the JSON)
    └── TurboFanActor        3D engine, health → color
```

## Roadmap

- [x] **Phase 1, visual MVP:** engine in UE5 colored by C-MAPSS data streamed from Python
- [ ] **Phase 2, predictive AI:** remaining useful life (RUL) model and anomaly detection, with alerts in UE5
  - [x] RUL model (Random Forest) evaluated on the official test set and streamed live to UE5
  - [ ] Anomaly detection and alerts in UE5
- [ ] **Phase 3, assistant:** LLM agent with tool calling over the telemetry and RAG over a maintenance manual, generating work orders
- [ ] **Phase 4, product:** fleet view, fault injection panel and cloud deployment with Pixel Streaming

## Dataset

A. Saxena, K. Goebel, D. Simon and N. Eklund, "Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation", *International Conference on Prognostics and Health Management (PHM08)*, 2008. NASA Ames Prognostics Center of Excellence.
