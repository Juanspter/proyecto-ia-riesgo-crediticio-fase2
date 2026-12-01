# Predicción de incumplimiento crediticio
## Proyecto de Inteligencia Artificial | Fase III - MLOps y GitOps

Proyecto académico orientado al desarrollo, evaluación, despliegue,
monitorización y gobernanza de una solución de inteligencia artificial
aplicada a la clasificación de riesgo crediticio.

## 1. Resumen ejecutivo

El proyecto implementa un modelo Random Forest para estimar la
probabilidad de incumplimiento crediticio mediante 12 variables
sintéticas.

La solución integra un pipeline automatizado de MLOps y GitOps,
con pruebas de código y datos, optimización del modelo, versionado,
contenerización, despliegue de pruebas, monitorización y auditoría.

El objetivo es demostrar la viabilidad técnica de una arquitectura
de inteligencia artificial funcional, reproducible, mantenible,
escalable y auditable.

**Aviso:** prototipo académico con datos sintéticos.
No utilizar para aprobar o rechazar créditos reales.

## 2. Valor potencial para el negocio

- Identificación temprana de posibles incumplimientos.
- Reducción de falsos negativos.
- Automatización de procesos de evaluación.
- Trazabilidad de modelos y decisiones técnicas.
- Reducción del riesgo operativo mediante controles automatizados.
- Mayor consistencia entre evaluación y despliegue.
- Fundamentos para una estrategia de escalamiento responsable.

Los beneficios económicos son potenciales y no representan
resultados financieros comprobados en una institución bancaria.

## 3. Stack tecnológico

| Tecnología | Función |
|---|---|
| Python 3.11 | Desarrollo de la solución |
| Scikit-learn | Entrenamiento y evaluación |
| Random Forest | Clasificación binaria |
| NumPy | Procesamiento de datos |
| FastAPI | Servicios de inferencia |
| HTML y JavaScript | Interfaz de usuario |
| Docker | Contenerización |
| GitHub | Control de versiones |
| GitHub Actions | Integración y despliegue continuo |
| MLflow | Seguimiento de experimentos |
| SQLite | Almacenamiento de registros MLflow |
| Pytest | Pruebas automatizadas |
| Playwright | Pruebas de integración frontend |
| YAML | Configuración declarativa GitOps |
| SHA-256 | Verificación de integridad |

## 4. Arquitectura de la solución

```mermaid
flowchart TD
    A[GitHub] --> B[GitHub Actions]
    B --> C[Validacion de datos]
    C --> D[Entrenamiento Random Forest]
    D --> E[Pruebas automatizadas]
    E --> F[Optimizacion del umbral]
    F --> G{Quality Gate}
    G -->|Rechazado| H[Bloquear despliegue]
    G -->|Aprobado| I[MLflow y versionado]
    I --> J[Dockerfile.mlops]
    K[GitOps deployment.yaml] --> L[Reconciliador GitOps]
    J --> L
    L --> M[Docker y FastAPI]
    N[Frontend HTML JS] --> M
    M --> O[Monitorizacion]
    O --> P[Auditoria automatizada]
    P --> Q[Evidencias descargables]
    H --> Q
```

## 5. Estructura del repositorio

```text
proyecto-ia-riesgo-crediticio-fase2/
|
|-- .github/workflows/
|   |-- pipeline-mlops.yml
|   |-- Otros workflows de pruebas
|
|-- app/
|   |-- main.py
|   |-- index.html
|
|-- model/
|   |-- train.py
|
|-- mlops/
|   |-- validar_datos.py
|   |-- evaluar_modelo.py
|   |-- optimizar_umbral.py
|   |-- registrar_modelo.py
|   |-- monitorear.py
|   |-- auditar.py
|
|-- gitops/
|   |-- deployment.yaml
|   |-- reconciliar.py
|
|-- tests/
|-- Dockerfile
|-- Dockerfile.mlops
|-- requirements.txt
|-- requirements-dev.txt
|-- README.md
```

Los archivos del modelo, metadatos y evidencias se generan
durante la ejecución del pipeline.

## 6. Pipeline automatizado MLOps

El pipeline ejecuta las siguientes etapas:

1. Obtención del código fuente.
2. Instalación de dependencias.
3. Validación de sintaxis.
4. Validación automatizada de datos.
5. Pruebas de rechazo de datos inválidos.
6. Entrenamiento Random Forest.
7. Pruebas automatizadas Python.
8. Optimización mediante validación cruzada.
9. Evaluación y Quality Gate.
10. Registro de experimentos mediante MLflow.
11. Versionado e identificación SHA-256.
12. Construcción de imagen Docker.
13. Reconciliación GitOps.
14. Verificación de idempotencia.
15. Simulación y recuperación de desviaciones.
16. Verificación de integridad del modelo desplegado.
17. Verificación del umbral de decisión.
18. Monitorización operativa.
19. Auditoría automatizada.
20. Publicación de evidencias.

El pipeline bloquea las etapas posteriores cuando se detecta
un incumplimiento de los criterios establecidos.

## 7. Evaluación y optimización del modelo

Configuración experimental:

- Algoritmo: Random Forest Classifier.
- Observaciones sintéticas: 5,000.
- Variables: 12.
- Entrenamiento: 3,750 observaciones.
- Evaluación: 1,250 observaciones.
- Validación cruzada estratificada: 5 particiones.
- Número de árboles: 160.
- Profundidad máxima: 10.
- Semilla aleatoria: 42.

### Resultados predictivos

Resultados de referencia de la ejecución #9.

| Métrica | Inicial | Optimizado | Quality Gate |
|---|---:|---:|---:|
| Accuracy | 93.76% | 93.52% | >=75% |
| Precision | 94.41% | 84.31% | >=70% |
| Recall | 68.78% | 77.83% | >=70% |
| F1-score | 79.58% | 80.94% | >=70% |
| ROC-AUC | 95.17% | 95.17% | >=75% |
| Umbral | 0.50 | 0.35 | Dinámico |

**Quality Gate: APROBADO.**

El umbral se seleccionó mediante predicciones fuera de cada
partición de entrenamiento, maximizando F1 entre los candidatos
que cumplían los criterios de aceptación.

El conjunto de prueba original se reutilizó para comprobar
la mejora, por lo que no constituye una nueva validación externa.

### Matriz de confusión

| Indicador | Inicial | Optimizado |
|---|---:|---:|
| Verdaderos negativos | 1020 | 997 |
| Falsos positivos | 9 | 32 |
| Falsos negativos | 69 | 49 |
| Verdaderos positivos | 152 | 172 |

Resultados principales:

- Incremento del recall: 9.05 puntos porcentuales.
- Reducción de falsos negativos: 28.99%.
- Detección de 20 incumplimientos sintéticos adicionales.
- Incremento de 23 falsos positivos.

El ajuste representa un compromiso entre detección de riesgo
y clasificación incorrecta de casos de cumplimiento.

## 8. Versionado y seguimiento con MLflow

MLflow registra:

- Parámetros del modelo.
- Métricas predictivas.
- Identificador del experimento.
- Commit de GitHub.
- Versión del modelo.
- Hash SHA-256.
- Artefactos de evaluación.
- Estado del Quality Gate.

Versión de referencia de la ejecución #9:

`v1.0.9-ddc4415f400e`

Se utiliza SQLite como backend de seguimiento.

Los registros y artefactos se conservan mediante las
evidencias descargables de GitHub Actions.

No se dispone de un Model Registry centralizado permanente.

## 9. GitOps y despliegue continuo

El archivo `gitops/deployment.yaml` establece el estado deseado
del entorno de pruebas.

El reconciliador automatizado verifica:

- Imagen Docker versionada.
- Estado del contenedor.
- Configuración de CPU y memoria.
- Puertos de comunicación.
- Disponibilidad de la API.
- Integridad SHA-256.
- Consistencia de los metadatos.
- Correspondencia del umbral evaluado y desplegado.

El umbral se obtiene dinámicamente de `model/metadata.json`.

### Configuración del entorno

| Componente | Configuración |
|---|---|
| Entorno | Staging |
| Réplicas | 1 |
| CPU | 1 núcleo |
| Memoria | 512 MiB |
| Puerto host | 8000 |
| Puerto contenedor | 8080 |
| Estrategia | Recreate |

El pipeline verifica la creación del contenedor,
la idempotencia y la recuperación después de detenerlo.

La reconciliación se ejecuta dentro de GitHub Actions.
No existe un controlador GitOps permanente ni un rollback
automático comprobado entre versiones diferentes.

## 10. Monitorización y observabilidad

Resultados medidos en la ejecución #9.

| Indicador | Resultado | Objetivo |
|---|---:|---:|
| Solicitudes | 100 | 100 |
| Solicitudes exitosas | 100 | 100 |
| Disponibilidad observada | 100% | >=99.5% |
| Latencia p95 | 25.53 ms | <=300 ms |
| Latencia promedio | 31.48 ms | Referencia |
| Throughput | 31.67 solicitudes/s | Referencia |
| Errores HTTP 5xx | 0% | <=1% |
| Alertas operativas | 0 | 0 |

Estado operativo de la prueba: NORMAL.

La monitorización genera registros estructurados con
identificadores de trazabilidad, códigos HTTP, latencia
y versión del modelo.

Los resultados corresponden a una prueba puntual de 100
solicitudes y no certifican disponibilidad mensual,
capacidad máxima ni operación continua 24/7.

## 11. Detección de data drift

Se utiliza Population Stability Index (PSI) para comprobar
la detección de cambios de distribución mediante simulación.

| Escenario | PSI |
|---|---:|
| Distribución normal simulada | 0.0083 |
| Data drift simulado | 2.0570 |
| Umbral de alerta | 0.20 |

El detector identificó correctamente el escenario de drift.

Esta prueba valida el mecanismo de detección en condiciones
sintéticas, no demuestra drift real del servicio productivo.

## 12. Gobernanza y Responsible AI

El proyecto incorpora controles automatizados de:

- Calidad de datos.
- Integridad del modelo.
- Trazabilidad.
- Versionado.
- Quality Gate.
- Registro de experimentos.
- Monitorización.
- Detección simulada de data drift.
- Declaración de restricciones de uso.
- Política de supervisión humana.

Resultado de referencia de la ejecución #9:

**12 de 12 controles de auditoría técnica aprobados.**

La evaluación de fairness con datos reales y la revisión
legal especializada permanecen pendientes.

No existe autorización para producción bancaria real.

## 13. Endpoints de la API

| Método | Endpoint | Función |
|---|---|---|
| GET | / | Interfaz de usuario |
| GET | /health | Estado de los archivos del modelo |
| GET | /model-info | Metadatos del modelo |
| POST | /predict | Predicción de incumplimiento |
| GET | /docs | Documentación Swagger |

Ejemplo de solicitud:

```json
{
  "features": [0,0,0,0,0,0,0,0,0,0,0,0]
}
```

La API devuelve la probabilidad estimada, clasificación,
umbral utilizado y aviso de uso académico.

## 14. Ejecución local sin Docker

Requisitos: Python 3.11 y Git.

```bash
git clone https://github.com/Juanspter/proyecto-ia-riesgo-crediticio-fase2.git
cd proyecto-ia-riesgo-crediticio-fase2
git checkout fase3-mlops

python -m venv .venv
```

Activación en Windows:

```powershell
.venv\Scripts\activate
```

Activación en Linux o macOS:

```bash
source .venv/bin/activate
```

Instalación y ejecución:

```bash
pip install -r requirements-dev.txt
pip install "mlflow>=2.17,<4" pyyaml

python -m mlops.validar_datos
python -m model.train
python -m pytest -q --ignore=tests/test_frontend_playwright.py
python -m mlops.optimizar_umbral
python -m mlops.evaluar_modelo
python -m mlops.registrar_modelo

uvicorn app.main:app --host 127.0.0.1 --port 8080
```

Interfaz:

http://localhost:8080

Documentación Swagger:

http://localhost:8080/docs

## 15. Ejecución mediante Docker

El Dockerfile original corresponde a la demostración
de la Fase II.

Dockerfile.mlops corresponde a la Fase III y empaqueta
el modelo previamente evaluado sin volver a entrenarlo.

Después de generar y aprobar el modelo:

```bash
docker build -f Dockerfile.mlops -t riesgo-crediticio-mlops:3.0 .
docker run --rm -p 127.0.0.1:8000:8080 --name riesgo-crediticio-staging riesgo-crediticio-mlops:3.0
```

Interfaz:

http://localhost:8000

Estas instrucciones requieren Docker instalado.

Alternativamente, el pipeline puede ejecutarse mediante
GitHub Actions sin instalar Docker Desktop en el equipo.

## 16. Ejecución automatizada en GitHub Actions

1. Entrar a la pestaña Actions.
2. Seleccionar Pipeline MLOps GitOps Fase III.
3. Consultar la ejecución correspondiente.
4. Abrir el trabajo mlops.
5. Revisar las etapas y resultados.
6. Descargar el artefacto evidencias-fase3-mlops.

El pipeline se activa automáticamente con los commits
y pull requests definidos en el workflow.

## 17. Evidencias y evolución del proyecto

[Consultar GitHub Actions](https://github.com/Juanspter/proyecto-ia-riesgo-crediticio-fase2/actions)

| Ejecución | Hallazgo o resultado |
|---|---|
| #1 | Quality Gate rechazado por recall insuficiente |
| #6 | Quality Gate aprobado; fallo de healthcheck |
| #7 | Reconciliación exitosa; umbral inconsistente |
| #8 | Pendiente conectar nuevo Dockerfile |
| #9 | Pipeline integral exitoso |
| #10 | Configuración GitOps actualizada |
| #11 | Reconciliación e integridad reforzadas |

### Ejecuciones exitosas de referencia

| Ejecución | Commit | Duración | Estado |
|---|---|---|---|
| #9 | cef5e8f | 1m 50s | Success |
| #11 | 1ccf570 | 2m 08s | Success |

Las métricas detalladas de este README corresponden
a las evidencias verificadas de la ejecución #9.

### Artefactos generados

- validacion_datos.json
- evaluacion_modelo.json
- optimizacion_umbral.json
- comparacion_umbrales.json
- registro_modelo.json
- metadata.json
- integridad_despliegue.json
- consistencia_umbral.json
- monitoreo.json
- alertas_operativas.json
- logs_operativos.jsonl
- auditoria.json
- reconciliacion_*.json
- pruebas.xml
- docker_logs.txt
- mlflow.db

## 18. Escalabilidad y FinOps

La arquitectura permite plantear una evolución hacia:

- Escalamiento horizontal.
- Optimización de recursos CPU y memoria.
- Reducción de tiempos de inferencia.
- Carga del modelo en memoria.
- Contenedores versionados.
- Despliegue en Google Cloud Run.
- Monitorización continua.
- Control de costos por solicitud.
- Presupuestos y alertas FinOps.

Estas medidas constituyen oportunidades de evolución.
No representan ahorros económicos comprobados.

## 19. Limitaciones y trabajo futuro

- Datos completamente sintéticos.
- Variables sin significado financiero real.
- Ausencia de validación externa independiente.
- Evaluación de fairness real pendiente.
- Revisión legal y regulatoria pendiente.
- Despliegue temporal mediante GitHub Actions.
- Ausencia de monitorización permanente.
- Ausencia de autenticación productiva.
- Rollback entre versiones pendiente de implementación.
- Pruebas de carga y escalabilidad pendientes.
- Actualización futura de dependencias de GitHub Actions.

## 20. Conclusiones

El proyecto demuestra la integración funcional de prácticas
de MLOps, GitOps, CI/CD, observabilidad y gobernanza técnica
en una solución académica de inteligencia artificial.

La optimización del umbral permitió superar el Quality Gate
sin reducir los criterios de aceptación.

La separación entre entrenamiento y despliegue permitió
preservar la integridad del modelo y sus metadatos.

El pipeline constituye una base técnica reproducible para
la evolución hacia soluciones industriales, sujeta a las
validaciones adicionales necesarias antes de producción.

---

Proyecto académico de gestión de proyectos de inteligencia
artificial.

Fase III | MLOps | GitOps | Responsible AI | Riesgo crediticio
