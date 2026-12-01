import numpy as np
import json
from pathlib import Path


def validar_datos(X, y):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y)

    controles = {
        "estructura_bidimensional": X.ndim == 2,
        "numero_variables": (
            X.ndim == 2 and X.shape[1] == 12
        ),
        "muestras_suficientes": (
            X.ndim == 2 and X.shape[0] >= 100
        ),
        "sin_valores_invalidos": bool(
            np.isfinite(X).all()
        ),
        "etiquetas_validas": bool(
            y.ndim == 1
            and set(np.unique(y)) == {0, 1}
        ),
        "dimensiones_consistentes": (
            X.ndim == 2
            and y.ndim == 1
            and X.shape[0] == len(y)
        )
    }

    aprobado = all(controles.values())

    return {
        "componente": "validacion_datos",
        "controles": controles,
        "estado": "APROBADO" if aprobado else "RECHAZADO"
    }


if __name__ == "__main__":
    rng = np.random.default_rng(42)

    X = rng.normal(0, 1, (1000, 12))
    y = rng.integers(0, 2, 1000)

    resultado = validar_datos(X, y)

    Path("evidencias_fase3").mkdir(exist_ok=True)

    Path(
        "evidencias_fase3/validacion_datos.json"
    ).write_text(
        json.dumps(resultado, indent=4),
        encoding="utf-8"
    )

    print(json.dumps(resultado, indent=4))

    if resultado["estado"] != "APROBADO":
        raise SystemExit(1)
