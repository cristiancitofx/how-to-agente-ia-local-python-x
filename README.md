<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logos/snsi-horizontal-blanco.png">
    <img src="docs/logos/snsi-horizontal-color.png" alt="SNSI – San Nicolás Servicios de Ingeniería" width="420">
  </picture>
</p>

# Agente de IA local con Python

Guía paso a paso para construir un **agente de IA que se ejecuta en tu propio equipo**, sin servicios en la nube. Empieza con un flujo simple y llega a *Tool Calling*, una base de datos SQLite, tests automáticos y evaluación con *LLM-as-a-Judge*.

| Pieza | Para qué |
| --- | --- |
| **LM Studio** | Ejecuta el modelo localmente y ofrece una API compatible con OpenAI |
| **Qwen 2.5 7B Instruct** | El modelo de lenguaje (LLM) del agente |
| **Python** + librería `openai` | El programa que habla con el modelo |
| **Pydantic** | Los contratos: valida lo que entra y sale de cada pieza |
| **pytest** | Tests y evaluación del agente |

```text
Usuario ── "¿Qué pedidos tiene Ana?" ──▶ LLM ── pide una herramienta ──▶ Contrato (Pydantic)
                                          ▲                                    │ valida
                                          └──────── resultado ◀── Herramienta (SQLite)
                                          │
                                          ▼
                                   Respuesta final
```

## Contenido

La guía completa está en **[How_To.md](How_To.md)**:

- **Parte 1 – Preparar el entorno:** Python, LM Studio, entorno virtual, dependencias y depuración en VS Code.
- **Parte 2 – Conceptos:** LLM y modelos, mensajes y roles, contrato, herramienta, flujo de trabajo con LLM frente a agente, y etapas y buenas prácticas para construirlos.
- **Parte 3 – El agente, nivel a nivel:** ocho niveles, cada uno con un concepto nuevo, resultados de pruebas reales y lecciones.
- **Parte 4 – Solución de problemas.**

Guía complementaria: **[Guia-LLM-Locales-Ollama-LM-Studio.md](Guia-LLM-Locales-Ollama-LM-Studio.md)**. Explica los términos, parámetros de generación (temperatura, contexto…) y opciones de hardware que se usan al correr LLM locales, y dónde se configura cada uno en Ollama y en LM Studio. El proyecto solo usa LM Studio; esta guía sirve como referencia general.

## Los niveles

Cada archivo `.py` corresponde a un nivel de la guía:

| Nivel | Archivo | Concepto nuevo |
| --- | --- | --- |
| 0 | `00_probar_conexion.py` | Comprobar que Python se conecta con LM Studio |
| 1 | `01_agente_basico.py` | LLM + contrato + herramienta |
| 2 | `02_salida_estructurada.py` | El modelo responde en JSON según el contrato |
| 3 | `03_reintento_validacion.py` | Si la respuesta no cumple el contrato, se reenvía el error al modelo |
| 4 | `04_varias_herramientas.py` | El LLM elige entre varias herramientas (unión discriminada) |
| 5 | `05_tool_calling.py` | *Tool Calling* real con `tools=` y el bucle del agente |
| 6 | `06_datos_reales.py` | Las herramientas consultan una base de datos SQLite |
| 7 | `07_tests_evaluacion.py` | Tests unitarios y evaluación con un conjunto de casos (`pytest`) |
| 8 | `08_llm_as_judge.py` | Un segundo modelo (DeepSeek R1) juzga las respuestas del agente |

Archivos de apoyo: `requirements.txt`, `pytest.ini` y `conftest.py` (este último añade al final de pytest el porcentaje de aciertos). La base de datos `tienda.db` la crea `06_datos_reales.py` la primera vez que se ejecuta.

## Requisitos

- **Python 3.10 o superior**
- **LM Studio** con el servidor activo en `http://localhost:1234`
- Modelos descargados en LM Studio:
  - `qwen2.5-7b-instruct-1m` (el agente, niveles 1 a 8)
  - `deepseek-r1-distill-qwen-14b` (el juez, nivel 8)
  - opcional: `llama-3.2-3b-instruct`, para comparar en los niveles 1 a 5
- **16 GB de RAM o más** recomendados (8 GB alcanzan para Llama 3.2 3B, pero no para el juez)

## Inicio rápido

```bash
# 1. Crear y activar el entorno virtual
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / Mac

# 2. Instalar las dependencias
pip install -r requirements.txt

# 3. Con LM Studio abierto y el servidor en marcha (Model Server → Running)
python 00_probar_conexion.py

# 4. Ejecutar cualquier nivel
python 05_tool_calling.py
```

Tests y evaluación:

```bash
pytest -v -m "not llm"     # solo los tests rápidos, sin el modelo
pytest -v                  # todo, incluida la evaluación con el modelo
python 08_llm_as_judge.py  # calibrar al juez y evaluar al agente (~8 min)
```

> **Windows:** si aparecen errores con tildes o emojis en la consola, ejecuta antes `$env:PYTHONUTF8=1` (PowerShell).

El identificador del modelo puede variar según la versión descargada. Compruébalo en `http://localhost:1234/v1/models` y, si hace falta, cámbialo en cada script (`model=` en los niveles 1 y 2, la variable `MODELO` desde el nivel 3). En los niveles 7 y 8 también se puede cambiar sin tocar el código, con las variables de entorno `MODELO` y `JUEZ`:

```powershell
$env:MODELO="llama-3.2-3b-instruct"; pytest -v -m llm
```

## Resultados

Medidos contra LM Studio en local con Qwen 2.5 7B Instruct (`temperature=0`):

| Medición | Resultado |
| --- | --- |
| Nivel 5, *Tool Calling* | Qwen 8/10, Llama 3.2 3B 3/10 |
| Nivel 7, `pytest` (tests unitarios + casos) | **27/30 (90 %)** tras el ciclo de corrección (antes, 24/30) |
| Nivel 8, juez DeepSeek R1 | **9/10** (antes, 8/10) |

Queda un **fallo conocido**, marcado como `xfail`: ante un estado de pedido que no existe, el modelo llama a la herramienta con otro estado válido. La guía documenta los intentos de corrección y las posibles soluciones en *Próximos pasos*.

## Lo que aprendes

- La diferencia entre un **flujo de trabajo con LLM** (tu código decide los pasos) y un **agente** (el modelo decide).
- Usar **contratos** con Pydantic para que los datos del modelo sean fiables.
- Diseñar **herramientas** con buenas descripciones y consultas SQL seguras.
- **Medir** al agente con tests, conjuntos de casos y un juez, y mejorarlo cambiando una cosa cada vez.

## Licencia

Este proyecto se distribuye bajo la licencia **MIT**. Ver [LICENSE](LICENSE).

El logo de SNSI (carpeta `docs/logos/`) no está incluido en la licencia MIT y no puede usarse sin autorización.
