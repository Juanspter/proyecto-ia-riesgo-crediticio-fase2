import json
import joblib
from pathlib import Path

from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)

from mlops.validar_datos import validar_datos


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidencias_fase3"
OUT.mkdir(exist_ok=True)

# Reproducir los datos del entrenamiento original
X, y = make_classification(
    n_samples=5000,
    n_features=12,
    n_informative=7,
    n_redundant=3,
    weights=[0.83, 0.17],
    class_sep=0.9,
    flip_y=0.025,
    random_state=42
)

# Validar los datos utilizados por el modelo
validacion = validar_datos(X, y)

(OUT / "validacion_datos.json").write_text(
    json.dumps(validacion, indent=4),
    encoding="utf-8"
)

if validacion["estado"] != "APROBADO":
    raise SystemExit("Datos rechazados")

# Reproducir la particion original
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    stratify=y,
    random_state=42
)

# Cargar el modelo previamente entrenado
modelo = joblib.load(
    ROOT / "model" / "credit_model.joblib"
)

# Generar predicciones
probabilidades = modelo.predict_proba(X_test)[:, 1]

meta = json.loads(
    (ROOT / "model" / "metadata.json").read_text(
        encoding="utf-8"
    )
)

umbral = float(meta["umbral_demo"])

predicciones = (
    probabilidades >= umbral
).astype(int)

# Calcular metricas
metricas = {
    "accuracy": float(
        accuracy_score(y_test, predicciones)
    ),
    "precision": float(
        precision_score(
            y_test, predicciones, zero_division=0
        )
    ),
    "recall": float(
        recall_score(
            y_test, predicciones, zero_division=0
        )
    ),
    "f1": float(
        f1_score(
            y_test, predicciones, zero_division=0
        )
    ),
    "roc_auc": float(
        roc_auc_score(y_test, probabilidades)
    )
}

# Criterios provisionales de aceptacion
criterios = {
    "accuracy": 0.75,
    "precision": 0.70,
    "recall": 0.70,
    "f1": 0.70,
    "roc_auc": 0.75
}

controles = {
    nombre: metricas[nombre] >= minimo
    for nombre, minimo in criterios.items()
}

aprobado = all(controles.values())

resultado = {
    "modelo": "Random Forest",
    "origen": "Datos sinteticos",
    "muestras_entrenamiento": len(X_train),
    "muestras_prueba": len(X_test),
    "umbral": umbral,
    "metricas": metricas,
    "criterios": criterios,
    "controles": controles,
    "matriz_confusion": confusion_matrix(
        y_test, predicciones
    ).tolist(),
    "quality_gate": (
        "APROBADO" if aprobado else "RECHAZADO"
    ),
    "autorizado_produccion_real": False
}

# Guardar evidencia de evaluacion
(OUT / "evaluacion_modelo.json").write_text(
    json.dumps(resultado, indent=4),
    encoding="utf-8"
)

print(json.dumps(resultado, indent=4))

# Bloquear el pipeline si no cumple
if not aprobado:
    raise SystemExit(
        "QUALITY GATE RECHAZADO"
    )

print("QUALITY GATE APROBADO")
