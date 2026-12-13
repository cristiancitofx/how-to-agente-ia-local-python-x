<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logos/snsi-horizontal-blanco.png">
    <img src="docs/logos/snsi-horizontal-color.png" alt="SNSI – San Nicolás Servicios de Ingeniería" width="420">
  </picture>
</p>

# Agente de IA local con Python

Curso práctico, en **ejercicios paso a paso**, para construir un **agente de IA que se ejecuta en tu propio equipo**, sin servicios en la nube. Empieza con un flujo simple y llega a *Tool Calling*, una base de datos SQLite, tests automáticos y evaluación con *LLM-as-a-Judge*.

> Versión en ejercicios del repositorio original [how-to-agente-ia-local-python](https://github.com/cristiancitofx/how-to-agente-ia-local-python) (en GitHub), que contiene la guía y el código completo sin ejercicios. En este repositorio, los nueve niveles (0 a 8) tienen su ejercicio, su solución y sus tests de verificación.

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

La guía completa está en **[How-To-Agente-LLM-Local.md](How-To-Agente-LLM-Local.md)**:

- **Parte 1 – Preparar el entorno:** Python, LM Studio, entorno virtual, dependencias y depuración en VS Code.
- **Parte 2 – Conceptos:** LLM y modelos, mensajes y roles, contrato, herramienta, flujo de trabajo con LLM frente a agente, y etapas y buenas prácticas para construirlos.
- **Parte 3 – El agente, nivel a nivel:** ocho niveles, cada uno con un concepto nuevo, resultados de pruebas reales, lecciones y su **ejercicio**.
- **Parte 4 – Solución de problemas.**

Guía complementaria: **[Guia-Configurar-LLM-Local.md](Guia-Configurar-LLM-Local.md)**. Explica los términos, parámetros de generación (temperatura, contexto…) y opciones de hardware que se usan al correr LLM locales, y dónde se configura cada uno en Ollama y en LM Studio. El proyecto solo usa LM Studio; esta guía sirve como referencia general.

## Cómo se usa

```text
ejercicios/   ← aquí trabajas: cada archivo tiene huecos marcados TODO [1], TODO [2]…
solucion/     ← los mismos archivos, resueltos y probados contra LM Studio
tests/        ← un test de verificación por nivel: te dice qué TODO falta o está mal
```

**¿Qué es un TODO?** Del inglés *"to do"* ("por hacer"): es cada hueco que hay que completar en un ejercicio, numerado `TODO [1]`, `TODO [2]`… Cada uno trae un comentario con lo que hay que hacer y una pista. Se completan en orden y sin cambiar los nombres de clases, funciones y variables, porque los tests los buscan por su nombre. Cuando un test falla, su mensaje empieza por el número del TODO que hay que revisar.

Para cada nivel:

1. Lee el nivel en [la guía](How-To-Agente-LLM-Local.md) y abre su archivo en `ejercicios/`. La sección *Ejercicio* del final de cada nivel resume qué completar.
2. Completa los `TODO` en orden. Cada uno trae una pista.
3. Comprueba tu código: `pytest tests/test_nivel_01.py -v`. Cada fallo indica el TODO que hay que revisar. Cuando pase, guarda el avance con un commit (ver *Trabaja con git*).
4. Ejecútalo: `python ejercicios/01_agente_basico.py`.
5. Compara con `solucion/01_agente_basico.py`.

Ejemplo con el `TODO [1]` del nivel 1. Antes:

```python
# TODO [1] Contrato: define lo que acepta la herramienta.
#   Un único campo, id_cliente, de tipo int.
#   Pista: los campos se declaran como atributos con su tipo:  nombre: tipo
class BuscarClienteInput(BaseModel):
    pass
```

Después: se sustituye `pass` (o la línea `raise NotImplementedError(...)`, en las funciones) por el código que pide el comentario, sin cambiar los nombres:

```python
class BuscarClienteInput(BaseModel):
    id_cliente: int
```

Para comprobar solo ese TODO: `pytest tests/test_nivel_01.py -v -k todo_1`. La guía tiene el ejemplo completo, con la salida de pytest antes y después (*Cómo usar esta guía → Qué es un TODO* y *Ejemplo: cómo completar un TODO*).

Cada ejercicio es **independiente**: lo de los niveles anteriores ya viene resuelto y solo tienes que completar lo nuevo.

Los tests usan un **cliente falso** del modelo: comprueban que la llamada al LLM está bien armada **sin necesidad de LM Studio**. Los tests marcados `llm` sí llaman al modelo real, y se saltan (*skip*) si el servidor no está encendido.

Los niveles 7 y 8 son distintos, porque tratan de **evaluar** al agente:

- **Nivel 7:** escribes tú los tests y los casos de evaluación. La verificación ejecuta tus tests contra el agente correcto (deben pasar) y contra 8 copias del agente con un error puesto a propósito (*mutantes*): contra cada una, alguno de tus tests debe fallar.
- **Nivel 8:** completas el juez (contrato, mensaje, llamada y ejemplos de calibración). La verificación usa un juez falso; un test aparte usa el juez real.

Los dos evalúan el agente de `solucion/06_datos_reales.py`, así que no dependen de haber terminado el nivel 6. Para evaluar el tuyo: `$env:RUTA_AGENTE="ejercicios/06_datos_reales.py"`.

## Los niveles

| Nivel | Archivo | Concepto nuevo | TODO |
| --- | --- | --- | --- |
| 0 | `00_probar_conexion.py` | Comprobar que Python se conecta con LM Studio | 3 |
| 1 | `01_agente_basico.py` | LLM + contrato + herramienta | 4 |
| 2 | `02_salida_estructurada.py` | El modelo responde en JSON según el contrato | 3 |
| 3 | `03_reintento_validacion.py` | Si la respuesta no cumple el contrato, se reenvía el error al modelo | 3 |
| 4 | `04_varias_herramientas.py` | El LLM elige entre varias herramientas (unión discriminada) | 4 |
| 5 | `05_tool_calling.py` | *Tool Calling* real con `tools=` y el bucle del agente | 5 |
| 6 | `06_datos_reales.py` | Las herramientas consultan una base de datos SQLite | 6 |
| 7 | `07_tests_evaluacion.py` | Tests unitarios y evaluación con un conjunto de casos (`pytest`): **escribes los tests** | 5 |
| 8 | `08_llm_as_judge.py` | Un segundo modelo (DeepSeek R1) juzga las respuestas del agente | 4 |

Archivos de apoyo: `requirements.txt`, `pytest.ini`, `tests/conftest.py` (carga tu archivo y simula el modelo) y `conftest.py` en `solucion/` y `ejercicios/` (añade al final de pytest del nivel 7 el porcentaje de aciertos). La base de datos `tienda.db` la crea `06_datos_reales.py`, en su misma carpeta, la primera vez que se ejecuta.

## Requisitos

- **Python 3.10 o superior**
- **LM Studio** con el servidor activo en `http://localhost:1234`
- Modelos descargados en LM Studio:
  - `qwen2.5-7b-instruct-1m` (el agente, niveles 1 a 8)
  - `deepseek-r1-distill-qwen-14b` (el juez, nivel 8)
  - opcional: `llama-3.2-3b-instruct`, para comparar en los niveles 1 a 5
- **16 GB de RAM o más** recomendados (8 GB alcanzan para Llama 3.2 3B, pero no para el juez)
- **15 GB libres en disco** para el curso completo: Qwen ocupa ~4,7 GB y DeepSeek ~8,4 GB (con 10 GB alcanza para los niveles 0 a 7)

## Empieza ahora

Además de los requisitos, necesitas **git**.

**1. Consigue tu copia del repositorio.** Elige un camino:

| Camino | Para quién | Cómo |
| --- | --- | --- |
| **Plantilla** (recomendado) | Tienes cuenta en GitHub y quieres guardar tu progreso en la nube | En la [página del repositorio](https://github.com/cristiancitofx/how-to-agente-ia-local-python-x), pulsa **Use this template → Create a new repository**, ponle un nombre y clona tu copia: `git clone https://github.com/<tu-usuario>/<tu-repositorio>.git` |
| **Clonar directamente** | Solo quieres practicar en tu computador | `git clone https://github.com/cristiancitofx/how-to-agente-ia-local-python-x.git` |

Con la plantilla, tu copia es un **repositorio nuevo e independiente**: tus cambios no afectan al original, y puedes subirlos a tu cuenta.

**2. Prepara el entorno y crea tu rama de trabajo**, desde la carpeta de tu copia:

```bash
cd <tu-repositorio>
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
git switch -c mi-solucion
```

**3. Comprueba la conexión y empieza el primer ejercicio**, con LM Studio abierto y el servidor en marcha (*Model Server → Running*):

```bash
python solucion/00_probar_conexion.py
pytest tests/test_nivel_00.py -v
```

Los tests del ejercicio empiezan **fallando**: tu misión es completar los `TODO` hasta que pasen.

## Trabaja con git

Guarda tu progreso en tu rama y deja `main` intacta como punto de partida. Todos los comandos se ejecutan desde la carpeta de tu copia.

**1. Tu rama de trabajo.** Si no la creaste al empezar: `git switch -c mi-solucion` (una sola vez).

**2. Por cada TODO:** complétalo, compruébalo y guarda el avance con un commit:

```bash
pytest tests/test_nivel_01.py -v -k todo_1
git commit -am "nivel 1: TODO [1] contrato"
```

Un commit por TODO te deja un historial de tu progreso (`git log --oneline`). Si usaste la plantilla, súbelo a tu cuenta con `git push -u origin mi-solucion` (la primera vez; después basta `git push`).

**3. Compara con la solución** cuando termines un nivel o si te quedas atascado:

```bash
git diff --no-index ejercicios/01_agente_basico.py solucion/01_agente_basico.py   # un nivel
git diff --no-index ejercicios solucion                                           # todos
```

Además de tu código, aparecen como diferencias la cabecera del ejercicio y los comentarios de los `TODO`, que la solución no tiene.

**¿Quieres empezar de nuevo?** Tienes dos opciones:

```bash
# Opción A: un solo archivo vuelve a su estado original
git restore --source main ejercicios/01_agente_basico.py

# Opción B: una rama nueva desde cero (tu rama anterior se conserva)
git switch -c intento-2 main
```

Antes de la opción B, guarda tus cambios con un commit (o descártalos con `git restore .`): git no cambia de rama si hay cambios sin guardar que se perderían.

`venv/` y `tienda.db` (la base de datos del nivel 6) no se guardan en git: están en `.gitignore`.

## Cómo usar un asistente de IA para aprender

Puedes resolver los ejercicios con ayuda de Claude, Copilot u otro asistente. Úsalo como **tutor**, no para que complete los `TODO` por ti: si los completa él, los tests quedan en verde, pero no habrás aprendido a construir el agente.

El repositorio incluye un [`AGENTS.md`](AGENTS.md) (y un [`CLAUDE.md`](CLAUDE.md) que lo carga, para Claude Code) que les indica a los asistentes que te guíen con pistas en lugar de darte la solución.

**Una buena forma de trabajar:**

1. Intenta el `TODO` por tu cuenta, con su comentario y su pista.
2. Si te trabas, pide una **pista**, no la solución.
3. Cuando pase el test, pide una **revisión** de tu código.
4. Ejecuta tu archivo con LM Studio para verlo funcionar con el modelo real.
5. Al final, compara con `solucion/` (ver *Trabaja con git*).

**Ejemplos de lo que puedes pedirle:**

| Para… | Pídele algo como… |
| --- | --- |
| Resolver un error de entorno | *"`python ejercicios/00_probar_conexion.py` me da `Connection error`, ¿qué pasa?"* |
| Entender un TODO | *"¿Qué me pide el `TODO [2]` del nivel 1? Explícamelo sin darme el código"* |
| Destrabarte | *"Dame una pista para el `TODO [3]` del nivel 5, sin la solución"* |
| Leer un fallo | *"Explícame esta salida de `pytest tests/test_nivel_03.py`: ¿qué significa la línea con `E`?"* |
| Entender un concepto | *"¿Por qué el contrato usa `StrictInt` y no `int`?"* |
| Revisar tu trabajo | *"Revisa mi `TODO [4]` del nivel 6: ¿es seguro frente a inyección SQL?"* |
| Nivel 7: un mutante sobrevive | *"El mutante `sin_filtro_estado` sobrevive: ¿qué comportamiento no estoy probando?"* |
| Comparar con la solución | *"Explícame las diferencias de `git diff --no-index ejercicios/01_agente_basico.py solucion/01_agente_basico.py`"* |

**Evita:**

- Pedir "completa todos los TODO del nivel".
- Aceptar código que no sabrías explicar línea por línea.
- Pedirle que copie el archivo de `solucion/`: para eso está la comparación del final.

## Comandos útiles

Tests de verificación de los ejercicios:

```bash
pytest -v                    # todos los niveles, sobre ejercicios/
pytest -v -m "not llm"       # solo los rápidos, sin el modelo
pytest -v --solucion         # los mismos tests, sobre solucion/
```

Tests y evaluación del agente (niveles 7 y 8). Cambia `solucion/` por `ejercicios/` para usar los tuyos:

```bash
pytest solucion/07_tests_evaluacion.py -v -m "not llm"   # solo los tests rápidos, sin el modelo
pytest solucion/07_tests_evaluacion.py -v                # todo, incluida la evaluación con el modelo
python solucion/08_llm_as_judge.py calibrar              # comprobar al juez (~5 min)
python solucion/08_llm_as_judge.py                       # calibrar al juez y evaluar al agente (~13 min)
```

> **Windows:** si aparecen errores con tildes o emojis en la consola, ejecuta antes `$env:PYTHONUTF8=1` (PowerShell).

El identificador del modelo puede variar según la versión descargada. Compruébalo en `http://localhost:1234/v1/models` y, si hace falta, cámbialo en la variable `MODELO` de cada script. En los niveles 7 y 8 también se puede cambiar sin tocar el código, con las variables de entorno `MODELO` y `JUEZ`:

```powershell
$env:MODELO="llama-3.2-3b-instruct"; pytest solucion/07_tests_evaluacion.py -v -m llm
```

## Resultados

Medidos contra LM Studio en local con Qwen 2.5 7B Instruct (`temperature=0`):

| Medición | Resultado |
| --- | --- |
| Nivel 5, *Tool Calling* | Qwen 8/10, Llama 3.2 3B 3/10 |
| Nivel 7, `pytest` (tests unitarios + casos) | **27/30 (90 %)** tras el ciclo de corrección (antes, 24/30) |
| Nivel 8, juez DeepSeek R1 | **9/10** (antes, 8/10) |
| Nivel 8, calibración del juez | 6/6; al repetirla con el mismo código, **5/6** (cambió el entorno, no el código) |

Queda un **fallo conocido**, marcado como `xfail`: ante un estado de pedido que no existe, el modelo llama a la herramienta con otro estado válido. La guía documenta los intentos de corrección y las posibles soluciones en *Próximos pasos*.

## Lo que aprendes

- La diferencia entre un **flujo de trabajo con LLM** (tu código decide los pasos) y un **agente** (el modelo decide).
- Usar **contratos** con Pydantic para que los datos del modelo sean fiables.
- Diseñar **herramientas** con buenas descripciones y consultas SQL seguras.
- **Medir** al agente con tests, conjuntos de casos y un juez, y mejorarlo cambiando una cosa cada vez.

## Licencia

Este proyecto se distribuye bajo la licencia **MIT**. Ver [LICENSE](LICENSE).

El logo de SNSI (carpeta `docs/logos/`) no está incluido en la licencia MIT y no puede usarse sin autorización.
