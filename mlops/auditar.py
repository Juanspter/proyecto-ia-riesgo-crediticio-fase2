import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidencias_fase3"
OUT.mkdir(exist_ok=True)

# Cargar configuracion y evidencias
config = yaml.safe_load(
    (ROOT / "gitops/deployment.yaml").read_text()
)

spec = config["spec"]
gobernanza = spec["governance"]

registro = json.loads(
    (OUT / "registro_modelo.json").read_text()
)

evaluacion = json.loads(
    (OUT / "evaluacion_modelo.json").read_text()
)

datos = json.loads(
    (OUT / "validacion_datos.json").read_text()
)

monitoreo = json.loads(
    (OUT / "monitoreo.json").read_text()
)

# Verificar integridad del modelo
archivo_modelo = ROOT / spec["model"]["artifact"]

hash_actual = hashlib.sha256(
    archivo_modelo.read_bytes()
).hexdigest()

# Controles de auditoria automatizada
controles = {
    "integridad_modelo": (
        hash_actual == registro["sha256"]
    ),
    "quality_gate_aprobado": (
        evaluacion["quality_gate"] == "APROBADO"
    ),
    "calidad_datos": (
        datos["estado"] == "APROBADO"
    ),
    "datos_sinteticos_declarados": (
        gobernanza["synthetic_data_only"] is True
    ),
    "supervision_humana_requerida": (
        gobernanza["human_approval_required"] is True
    ),
    "produccion_no_autorizada": (
        gobernanza["production_authorized"] is False
    ),
    "version_identificada": bool(
        registro["version"]
    ),
    "commit_identificado": bool(
        registro["commit"]
    ),
    "experimento_mlflow_registrado": bool(
        registro["mlflow_run_id"]
    ),
    "monitoreo_satisfactorio": (
        monitoreo["estado"] == "NORMAL"
    )
}

# Verificar trazabilidad de solicitudes
logs = [
    json.loads(linea)
    for linea in (
        OUT / "logs_operativos.jsonl"
    ).read_text().splitlines()
    if linea.strip()
]

ids = [log.get("trace_id") for log in logs]

controles["trazabilidad_basica"] = (
    len(logs) == monitoreo["solicitudes"]
    and len(logs) > 0
    and all(ids)
    and len(set(ids)) == len(ids)
)

# Funcion para calcular Population Stability Index
def calcular_psi(referencia, actual):

    bordes = np.unique(
        np.quantile(
            referencia,
            np.linspace(0, 1, 11)
        )
    )

    bordes[0] = -np.inf
    bordes[-1] = np.inf

    p = np.histogram(
        referencia, bins=bordes
    )[0] / len(referencia)

    q = np.histogram(
        actual, bins=bordes
    )[0] / len(actual)

    p = np.clip(p, 1e-6, None)
    q = np.clip(q, 1e-6, None)

    return float(
        np.sum((q - p) * np.log(q / p))
    )


# Simulacion controlada de data drift
rng = np.random.default_rng(42)

referencia = rng.normal(0, 1, 5000)
normal = rng.normal(0, 1, 5000)
drift = rng.normal(1.5, 1, 5000)

psi_normal = calcular_psi(
    referencia, normal
)

psi_drift = calcular_psi(
    referencia, drift
)

limite_psi = spec["monitoring"]["psi_threshold"]

controles["detector_drift_validado"] = (
    psi_normal < limite_psi
    and psi_drift >= limite_psi
)

# Resultado de auditoria
aprobado = all(controles.values())

resultado = {
    "fecha_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "version_modelo": registro["version"],
    "commit": registro["commit"],
    "controles": controles,
    "data_drift_simulado": {
        "psi_normal": psi_normal,
        "psi_incidente": psi_drift,
        "umbral": limite_psi,
        "alerta_detectada": (
            psi_drift >= limite_psi
        )
    },
    "fairness": {
        "estado": "PENDIENTE_VALIDACION_REAL",
        "motivo": (
            "No existen atributos demograficos "
            "ni datos bancarios reales"
        )
    },
    "cumplimiento_legal": (
        "REQUIERE_REVISION_ESPECIALIZADA"
    ),
    "estado_auditoria_tecnica": (
        "APROBADO" if aprobado else "RECHAZADO"
    ),
    "autorizado_produccion_real": False
}

(OUT / "auditoria.json").write_text(
    json.dumps(resultado, indent=4),
    encoding="utf-8"
)

print(json.dumps(resultado, indent=4))

if not aprobado:
    raise SystemExit("AUDITORIA RECHAZADA")

print("AUDITORIA TECNICA SATISFACTORIA")
