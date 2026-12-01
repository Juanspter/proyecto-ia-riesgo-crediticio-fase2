import json
import time
import uuid
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidencias_fase3"
OUT.mkdir(exist_ok=True)

config = yaml.safe_load(
    (ROOT / "gitops/deployment.yaml").read_text()
)

spec = config["spec"]
slo = spec["monitoring"]

puerto = spec["ports"]["host"]
url = f"http://127.0.0.1:{puerto}/predict"

registro = json.loads(
    (OUT / "registro_modelo.json").read_text()
)

rng = np.random.default_rng(42)

logs = []
latencias = []
exitos = 0
errores_5xx = 0
alertas = []

inicio_total = time.perf_counter()

# Ejecutar 100 solicitudes de prueba
for i in range(100):

    trace_id = uuid.uuid4().hex

    datos = {
        "features": rng.normal(
            0, 1, 12
        ).tolist()
    }

    solicitud = urllib.request.Request(
        url,
        data=json.dumps(datos).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-Trace-ID": trace_id
        },
        method="POST"
    )

    inicio = time.perf_counter()
    status = 0
    respuesta_valida = False

    try:
        with urllib.request.urlopen(
            solicitud, timeout=5
        ) as respuesta:

            status = respuesta.status
            cuerpo = json.loads(respuesta.read())

            respuesta_valida = (
                status == 200
                and "probabilidad_incumplimiento"
                in cuerpo
                and "clasificacion" in cuerpo
            )

    except urllib.error.HTTPError as error:
        status = error.code

    except Exception:
        status = 0

    latencia = (
        time.perf_counter() - inicio
    ) * 1000

    latencias.append(latencia)

    if respuesta_valida:
        exitos += 1

    if 500 <= status <= 599:
        errores_5xx += 1

    logs.append({
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "trace_id": trace_id,
        "endpoint": "/predict",
        "status": status,
        "latencia_ms": round(latencia, 4),
        "respuesta_valida": respuesta_valida,
        "version_modelo": registro["version"]
    })

duracion = time.perf_counter() - inicio_total

total = len(logs)
disponibilidad = exitos / total
tasa_errores = errores_5xx / total
p95 = float(np.percentile(latencias, 95))
throughput = total / duracion

# Evaluar objetivos operativos
if p95 > slo["latency_p95_ms"]:
    alertas.append({
        "tipo": "latencia",
        "severidad": "P1",
        "valor": p95,
        "limite": slo["latency_p95_ms"],
        "accion": "Investigar saturacion"
    })

if disponibilidad < slo["availability_slo"]:
    alertas.append({
        "tipo": "disponibilidad",
        "severidad": "P1",
        "valor": disponibilidad,
        "accion": "Escalar incidente"
    })

if tasa_errores > slo["error_rate_max"]:
    alertas.append({
        "tipo": "errores_5xx",
        "severidad": "P1",
        "valor": tasa_errores,
        "accion": "Revisar API y contenedor"
    })

resultado = {
    "entorno": "staging",
    "version_modelo": registro["version"],
    "solicitudes": total,
    "solicitudes_exitosas": exitos,
    "disponibilidad_observada": disponibilidad,
    "latencia_p95_ms": p95,
    "latencia_promedio_ms": float(
        np.mean(latencias)
    ),
    "throughput_solicitudes_segundo": throughput,
    "tasa_errores_5xx": tasa_errores,
    "alertas": alertas,
    "estado": (
        "NORMAL" if not alertas else "ALERTA"
    ),
    "produccion_real": False
}

# Guardar evidencias
(OUT / "monitoreo.json").write_text(
    json.dumps(resultado, indent=4),
    encoding="utf-8"
)

(OUT / "alertas_operativas.json").write_text(
    json.dumps(alertas, indent=4),
    encoding="utf-8"
)

with (OUT / "logs_operativos.jsonl").open(
    "w", encoding="utf-8"
) as archivo:

    for log in logs:
        archivo.write(
            json.dumps(log) + "\n"
        )

print(json.dumps(resultado, indent=4))

if alertas:
    raise SystemExit(
        "ALERTAS OPERATIVAS DETECTADAS"
    )

print("MONITOREO OPERATIVO SATISFACTORIO")
