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

config = yaml.safe_load(
    (ROOT / "gitops/deployment.yaml").read_text()
)

spec = config["spec"]
nombre = spec["container_name"]
puerto = spec["ports"]["host"]

registro = json.loads(
    (OUT / "registro_modelo.json").read_text()
)

if registro["quality_gate"] != "APROBADO":
    raise SystemExit("Despliegue bloqueado")

if spec["governance"]["production_authorized"]:
    raise SystemExit("Produccion no autorizada")

modelo = ROOT / spec["model"]["artifact"]

hash_actual = hashlib.sha256(
    modelo.read_bytes()
).hexdigest()

if hash_actual != registro["sha256"]:
    raise SystemExit("Error de integridad del modelo")

imagen = (
    f'{spec["image"]}:{registro["version"]}'
)

def ejecutar(*args):
    return subprocess.check_output(
        list(args),
        text=True
    ).strip()

# Obtener el identificador de la imagen deseada
imagen_id = ejecutar(
    "docker", "image", "inspect",
    imagen, "--format", "{{.Id}}"
)

# Estado actual del contenedor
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

cpu = int(float(spec["resources"]["cpu"]) * 1e9)
memoria = int(
    spec["resources"]["memory"].rstrip("m")
) * 1024 * 1024

puerto_interno = str(spec["ports"]["container"])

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

# Verificar el estado aplicado
final = json.loads(
    ejecutar("docker", "inspect", nombre)
)[0]

if not coincide(final):
    raise SystemExit("Reconciliacion incompleta")

# Comprobar disponibilidad de la API
url = (
    f"http://127.0.0.1:{puerto}"
    + spec["healthcheck"]["path"]
)

limite = time.monotonic() + spec[
    "healthcheck"
]["timeout_seconds"]

salud = False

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
            break

    except Exception:
        pass

    time.sleep(2)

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
    "produccion_autorizada": False
}

# Conservar evidencia de cada reconciliacion
archivo = OUT / (
    f"reconciliacion_{time.time_ns()}.json"
)

archivo.write_text(
    json.dumps(resultado, indent=4),
    encoding="utf-8"
)

print(json.dumps(resultado, indent=4))

if not salud:
    raise SystemExit("Healthcheck fallido")

print("RECONCILIACION GITOPS EXITOSA")
