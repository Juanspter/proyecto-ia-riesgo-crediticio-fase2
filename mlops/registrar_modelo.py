import json
import hashlib
import os
import shutil
import mlflow
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidencias_fase3"
OUT.mkdir(exist_ok=True)

# Configuracion de MLflow mediante SQLite
mlflow.set_tracking_uri(
    f"sqlite:///{OUT / 'mlflow.db'}"
)

mlflow.set_experiment(
    "Fase3_Riesgo_Crediticio_MLOps"
)

# Archivos generados por entrenamiento y evaluacion
archivo_modelo = ROOT / "model" / "credit_model.joblib"

archivo_evaluacion = OUT / "evaluacion_modelo.json"

evaluacion = json.loads(
    archivo_evaluacion.read_text(encoding="utf-8")
)

# Registrar solamente modelos aprobados
if evaluacion["quality_gate"] != "APROBADO":
    raise SystemExit("Modelo rechazado por Quality Gate")

# Identificacion de la version
commit = os.getenv("GITHUB_SHA", "ejecucion-local")
run_number = os.getenv("GITHUB_RUN_NUMBER", "0")

hash_modelo = hashlib.sha256(
    archivo_modelo.read_bytes()
).hexdigest()

version = f"v1.0.{run_number}-{hash_modelo[:12]}"

# Registro del experimento
with mlflow.start_run(run_name=version) as run:

    mlflow.log_params({
        "algoritmo": "Random Forest",
        "version": version,
        "commit": commit,
        "umbral": evaluacion["umbral"],
        "origen_datos": "sinteticos",
        "sha256": hash_modelo
    })

    mlflow.log_metrics(evaluacion["metricas"])

    mlflow.set_tags({
        "quality_gate": "APROBADO",
        "entorno": "pruebas",
        "produccion_autorizada": "false"
    })

    mlflow.log_artifact(str(archivo_modelo))
    mlflow.log_artifact(str(archivo_evaluacion))

    registro = {
        "version": version,
        "commit": commit,
        "sha256": hash_modelo,
        "mlflow_run_id": run.info.run_id,
        "fecha_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "metricas": evaluacion["metricas"],
        "quality_gate": "APROBADO",
        "entorno": "pruebas",
        "autorizado_produccion_real": False
    }

    (OUT / "registro_modelo.json").write_text(
        json.dumps(registro, indent=4),
        encoding="utf-8"
    )

    mlflow.log_artifact(
        str(OUT / "registro_modelo.json")
    )

# Conservar una copia versionada del modelo
carpeta_version = OUT / "modelos" / version
carpeta_version.mkdir(parents=True, exist_ok=True)

shutil.copy2(
    archivo_modelo,
    carpeta_version / "credit_model.joblib"
)

print(json.dumps(registro, indent=4))
print("MODELO VERSIONADO CORRECTAMENTE")
