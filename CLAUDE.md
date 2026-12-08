# AeroEngineTwin

Gemelo digital de una flota de motores turbofan con mantenimiento predictivo. Es un proyecto de portafolio para conseguir trabajo remoto en simulación, gemelos digitales y Unreal Engine.

## Sobre mí (el desarrollador)

- Soy Saul: ingeniero mecatrónico, unos 10 años como técnico aeronáutico en Avianca y desarrollador de Unreal (C++) y Unity (C#).
- Sé C++ y C# bien. **Estoy retomando Python** después de varios años, y la IA predictiva, Docker y Pixel Streaming son **nuevos para mí**.
- Trabajo en Windows con PowerShell. Uso Rider para C++/Unreal y visual studio para Python.
- Respóndeme siempre en español.

## Cómo quiero que me ayudes

El objetivo es **aprender**, no solo terminar el proyecto. En una entrevista tengo que poder explicar cada parte.

- No escribas funcionalidades completas por mí. Guíame, explica el porqué y déjame escribir las partes importantes.
- Explica los conceptos nuevos (pandas, machine learning, WebSockets, Docker) con analogías de C++, C# o Unreal cuando ayude.
- Cuando revises mi código, señala los errores y explica la causa antes de corregirlos.
- Ve paso a paso: un paso, lo pruebo, y seguimos.
- Si algo que pido es mala práctica, dímelo.

## Arquitectura

```
Dataset NASA C-MAPSS
  → Simulador de sensores (Python): reproduce ciclos y aplica fallas
  → Modelo de IA (Python): vida útil restante (RUL) y anomalías
  → WebSocket (JSON)
  → Aplicación UE5/C++: vista de flota, gemelo 3D, telemetría y alertas,
    panel de inyección de fallas, chat del asistente
  → Pixel Streaming en un servidor GPU en la nube → navegador

Agente LLM (Python): tool calling sobre la telemetría + RAG sobre un
manual de mantenimiento escrito por mí; genera órdenes de trabajo.
```

El proyecto es 100% digital: no hay hardware físico.

## Estructura del repositorio

```
AeroEngineTwin/            ← raíz del repo (C:\AeroEngineTwin\AeroEngineTwin)
├── .gitignore             ← reglas generales: Python, BackEnd/data/, .idea/
├── .gitattributes         ← Git LFS: *.uasset, *.umap, *.fbx
├── BackEnd/               ← todo lo de Python
│   ├── .venv/             ← entorno virtual: NO poner código aquí
│   ├── data/              ← dataset descargado: no se sube a Git
│   └── notebooks/         ← exploración (01_exploracion_fd001.ipynb)
└── UnrealEngine/
    └── AeroEngineTwin/    ← proyecto UE 5.8 C++ (plantilla Blank)
        ├── .gitignore     ← plantilla de Unreal (debe estar junto al .uproject)
        ├── Content/Map/JetEngineMap.umap   ← mapa por defecto
        └── Source/AeroEngineTwin/          ← módulo C++ (Public/ y Private/)
```

## Reglas del proyecto

- El código de Python va en `BackEnd/`, nunca dentro de `BackEnd/.venv/`.
- Antes de ejecutar Python, el entorno debe estar activo: `BackEnd\.venv\Scripts\activate`.
- Los datos descargados van en `BackEnd/data/` y no se suben al repositorio; el README explica cómo obtenerlos.
- Los assets de Unreal (`.uasset`, `.umap`) se guardan con Git LFS.
- Código de C++ limpio y comentado; nada de lógica importante solo en Blueprints.

## Fases

1. **MVP visual (actual):** motor en UE5 que cambia de color con datos de C-MAPSS enviados desde Python por WebSocket.
2. **IA predictiva:** modelo de vida útil restante y detección de anomalías, con alertas en UE5.
3. **Asistente:** agente LLM con tool calling y RAG que genera órdenes de trabajo.
4. **Producto:** vista de flota, panel de inyección de fallas y despliegue con Pixel Streaming.

## Estado actual

- Hecho: repositorio, `.gitignore`, entorno virtual (pandas, jupyter, matplotlib),
  repaso de Python y exploración de FD001 (`BackEnd/notebooks/01_exploracion_fd001.ipynb`).
- Decisión: 14 sensores útiles para el modelo; 5 para UE5
  (`VIS_SENSORS = ["s15", "s2", "s3", "s11", "s4"]`, todos suben con la degradación).
  El porqué está en la conclusión del notebook.
- Hecho en UE5: proyecto C++ con Git LFS y `ATurboFanActor` (mesh como raíz, sin tick:
  los datos llegarán por eventos del WebSocket).
- Siguiente: material con parámetro de color + `UMaterialInstanceDynamic` y una función
  `SetHealth(float)` de verde a rojo en `ATurboFanActor`.
