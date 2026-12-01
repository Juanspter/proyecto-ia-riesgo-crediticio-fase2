import json
import subprocess
import time
import urllib.request
import hashlib
from pathlib import Path
from datetime import datetime, timezone

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidencias_fase3"
OUT.mkdir(exist_ok=True)

# Cargar estado deseado desde Git
config = yaml.safe_load(
    (ROOT / "gitops/deployment.yaml").read_text()
)

spec = config["spec"]
nombre = spec["container_name"]
puerto = spec["ports"]["host"]

# Cargar registro y evaluacion del modelo
registro = json.loads(
    (OUT / "registro_modelo.json").read_text()
)

evaluacion = json.loads(
    (OUT / "evaluacion_modelo.json").read_text()
)

# Controles previos al despliegue
if registro["quality_gate"] != "APROBADO":
    raise SystemExit("Despliegue bloqueado")

if evaluacion["quality_gate"] != "APROBADO":
    raise SystemExit("Evaluacion no aprobada")

if spec["governance"]["production_authorized"]:
    raise SystemExit("Produccion no autorizada")

# Verificar integridad del modelo
modelo = ROOT / spec["model"]["artifact"]

hash_actual = hashlib.sha256(
    modelo.read_bytes()
).hexdigest()

if hash_actual != registro["sha256"]:
    raise SystemExit("Error de integridad del modelo")

# Leer umbral dinamico desde los metadatos
archivo_meta = ROOT / spec["model"]["metadata"]

meta = json.loads(
    archivo_meta.read_text(encoding="utf-8")
)

clave_umbral = spec["model"]["threshold_key"]

if archivo_meta.name != spec["model"]["threshold_source"]:
    raise SystemExit("Fuente de umbral incorrecta")

umbral_deseado = float(meta[clave_umbral])

if not 0 < umbral_deseado < 1:
    raise SystemExit("Umbral fuera de rango")

umbral_evaluado = float(evaluacion["umbral"])

if umbral_deseado != umbral_evaluado:
    raise SystemExit("Umbral diferente al evaluado")

# Identificar imagen versionada
imagen = (
    f'{spec["image"]}:{registro["version"]}'
)

def ejecutar(*args):
    return subprocess.check_output(
        list(args),
        text=True
    ).strip()

imagen_id = ejecutar(
    "docker", "image", "inspect",
    imagen, "--format", "{{.Id}}"
)

# Consultar estado actual
consulta = subprocess.run(
    ["docker", "inspect", nombre],
    capture_output=True,
    text=True
)

actual = (
    json.loads(consulta.stdout)[0]
    if consulta.returncode == 0
    else None
)

cpu = int(
    float(spec["resources"]["cpu"]) * 1e9
)

memoria = int(
    spec["resources"]["memory"].rstrip("m")
) * 1024 * 1024

puerto_interno = str(
    spec["ports"]["container"]
)

# Comparar estado actual y deseado
def coincide(estado):

    if not estado:
        return False

    host = estado["HostConfig"]

    puertos = host.get("PortBindings") or {}

    bindings = puertos.get(
        puerto_interno + "/tcp"
    ) or []

    return (
        estado["Image"] == imagen_id
        and estado["State"]["Running"]
        and host["NanoCpus"] == cpu
        and host["Memory"] == memoria
        and any(
            p["HostPort"] == str(puerto)
            and p["HostIp"] == "127.0.0.1"
            for p in bindings
        )
    )

if spec["replicas"] != 1:
    raise SystemExit(
        "Este prototipo admite una replica"
    )

desviacion = not coincide(actual)

# Aplicar reconciliacion
if desviacion:

    if actual:
        ejecutar("docker", "rm", "-f", nombre)

    ejecutar(
        "docker", "run", "-d",
        "--name", nombre,
        "--cpus", str(spec["resources"]["cpu"]),
        "--memory", spec["resources"]["memory"],
        "-p", f"127.0.0.1:{puerto}:{puerto_interno}",
        imagen
    )

    accion = "DESPLIEGUE_RECONCILIADO"

else:

    accion = "SIN_CAMBIOS"

# Verificar estado aplicado
final = json.loads(
    ejecutar("docker", "inspect", nombre)
)[0]

if not coincide(final):
    raise SystemExit("Reconciliacion incompleta")

# Comprobar disponibilidad de la API
base_url = f"http://127.0.0.1:{puerto}"

url = (
    base_url
    + spec["healthcheck"]["path"]
)

limite = time.monotonic() + spec[
    "healthcheck"
]["timeout_seconds"]

salud = False
umbral_desplegado = None
consistencia_umbral = False
ultimo_error = None

while time.monotonic() < limite:

    try:

        with urllib.request.urlopen(
            url, timeout=3
        ) as respuesta:

            salud = (
                respuesta.status ==
                spec["healthcheck"]["expected_status"]
            )

        if salud:

            with urllib.request.urlopen(
                base_url + "/model-info",
                timeout=3
            ) as respuesta:

                meta_api = json.loads(
                    respuesta.read()
                )

            umbral_desplegado = float(
                meta_api[clave_umbral]
            )

            consistencia_umbral = (
                umbral_desplegado == umbral_deseado
            )

            if consistencia_umbral:
                break

            ultimo_error = "Umbral inconsistente"

    except Exception as error:

        ultimo_error = str(error)

    time.sleep(2)

# Verificar integridad dentro del contenedor
hash_contenedor = ejecutar(
    "docker", "exec", nombre,
    "sha256sum",
    "/srv/" + spec["model"]["artifact"]
).split()[0]

hash_meta_local = hashlib.sha256(
    archivo_meta.read_bytes()
).hexdigest()

hash_meta_contenedor = ejecutar(
    "docker", "exec", nombre,
    "sha256sum",
    "/srv/" + spec["model"]["metadata"]
).split()[0]

integridad_modelo = (
    hash_contenedor == hash_actual
)

integridad_metadata = (
    hash_meta_contenedor == hash_meta_local
)

# Resultado integral de reconciliacion
resultado = {
    "fecha_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "entorno": "staging",
    "version_modelo": registro["version"],
    "commit": registro["commit"],
    "sha256": hash_actual,
    "imagen": imagen,
    "imagen_id": imagen_id,
    "contenedor": nombre,
    "desviacion_detectada": desviacion,
    "accion": accion,
    "estado_deseado_aplicado": coincide(final),
    "healthcheck": salud,
    "umbral_deseado": umbral_deseado,
    "umbral_evaluado": umbral_evaluado,
    "umbral_desplegado": umbral_desplegado,
    "consistencia_umbral": consistencia_umbral,
    "integridad_modelo": integridad_modelo,
    "integridad_metadata": integridad_metadata,
    "ultimo_error": (
        None if salud and consistencia_umbral
        else ultimo_error
    ),
    "produccion_autorizada": False
}

# Guardar evidencia de reconciliacion
archivo = OUT / (
    f"reconciliacion_{time.time_ns()}.json"
)

archivo.write_text(
    json.dumps(resultado, indent=4),
    encoding="utf-8"
)

print(json.dumps(resultado, indent=4))

# Bloquear ante cualquier inconsistencia
if not salud:
    raise SystemExit("Healthcheck fallido")

if not consistencia_umbral:
    raise SystemExit("Umbral desplegado inconsistente")

if not integridad_modelo:
    raise SystemExit("Modelo desplegado inconsistente")

if not integridad_metadata:
    raise SystemExit("Metadatos desplegados inconsistentes")

print("RECONCILIACION GITOPS EXITOSA")
