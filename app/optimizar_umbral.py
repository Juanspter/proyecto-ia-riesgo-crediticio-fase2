import json
from pathlib import Path

import numpy as np

from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_val_predict
)
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidencias_fase3"
OUT.mkdir(exist_ok=True)

# Reproducir los datos originales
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

# Reservar el conjunto de prueba
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    stratify=y,
    random_state=42
)

# Misma configuracion del modelo original
modelo = RandomForestClassifier(
    n_estimators=160,
    min_samples_leaf=6,
    max_depth=10,
    n_jobs=1,
    random_state=42
)

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# Predicciones fuera de cada fold de entrenamiento
probabilidades = cross_val_predict(
    modelo,
    X_train,
    y_train,
    cv=cv,
    method="predict_proba"
)[:, 1]

auc = float(
    roc_auc_score(y_train, probabilidades)
)

resultados = []

# Evaluar diferentes umbrales
for valor in np.arange(0.20, 0.61, 0.01):

    umbral = round(float(valor), 2)

    predicciones = (
        probabilidades >= umbral
    ).astype(int)

    metricas = {
        "umbral": umbral,
        "accuracy": float(
            accuracy_score(y_train, predicciones)
        ),
        "precision": float(
            precision_score(
                y_train,
                predicciones,
                zero_division=0
            )
        ),
        "recall": float(
            recall_score(
                y_train,
                predicciones,
                zero_division=0
            )
        ),
        "f1": float(
            f1_score(
                y_train,
                predicciones,
                zero_division=0
            )
        ),
        "roc_auc": auc
    }

    metricas["aprobado"] = (
        metricas["accuracy"] >= 0.75
        and metricas["precision"] >= 0.70
        and metricas["recall"] >= 0.70
        and metricas["f1"] >= 0.70
        and metricas["roc_auc"] >= 0.75
    )

    resultados.append(metricas)

# Conservar evidencia de todos los umbrales
(OUT / "comparacion_umbrales.json").write_text(
    json.dumps(resultados, indent=4),
    encoding="utf-8"
)

candidatos = [
    r for r in resultados if r["aprobado"]
]

if not candidatos:
    raise SystemExit(
        "Ningun umbral cumple los criterios"
    )

# Maximizar F1 entre los candidatos aprobados
mejor = max(
    candidatos,
    key=lambda r: (r["f1"], r["recall"])
)

# Actualizar los metadatos del modelo
archivo_meta = ROOT / "model" / "metadata.json"

meta = json.loads(
    archivo_meta.read_text(encoding="utf-8")
)

meta["umbral_demo"] = mejor["umbral"]
meta["metodo_umbral"] = "validacion_cruzada_5_folds"

archivo_meta.write_text(
    json.dumps(meta, indent=4),
    encoding="utf-8"
)

resultado = {
    "umbral_original": 0.50,
    "umbral_optimizado": mejor["umbral"],
    "metodo": "StratifiedKFold_5",
    "muestras_optimizacion": len(X_train),
    "conjunto_prueba_reservado": len(X_test),
    "metricas_validacion_cruzada": mejor,
    "autorizado_produccion_real": False
}

(OUT / "optimizacion_umbral.json").write_text(
    json.dumps(resultado, indent=4),
    encoding="utf-8"
)

print(json.dumps(resultado, indent=4))
print("UMBRAL OPTIMIZADO CORRECTAMENTE")
