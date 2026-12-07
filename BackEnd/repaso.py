# 1. Un diccionario: una lectura de sensores del motor
lectura = {"motor": 1, "ciclo": 1, "temperatura": 641.8, "presion": 1589.7}

# Así se lee un valor del diccionario, usando su nombre (clave)
print("Temperatura de la primera lectura:", lectura["temperatura"])

# 2. Una lista de lecturas
lecturas = [
    {"motor": 1, "ciclo": 1, "temperatura": 641.8},
    {"motor": 1, "ciclo": 2, "temperatura": 642.1},
    {"motor": 1, "ciclo": 3, "temperatura": 643.5},
]

# 3. Una función: devuelve True si la temperatura pasa el límite
#    "limite=643.0" es un valor por defecto, como en C++
def esta_caliente(lectura, limite=643.0):
    return lectura["temperatura"] > limite

# 4. Un ciclo que recorre todas las lecturas
for l in lecturas:
    estado = "ALERTA" if esta_caliente(l) else "ok"
    print(f"Ciclo {l['ciclo']}: {l['temperatura']} -> {estado}")

def promedio_temperatura(lecturas):
    total = sum(l["temperatura"] for l in lecturas)
    return total / len(lecturas)

print("Promedio de temperatura:", promedio_temperatura(lecturas))