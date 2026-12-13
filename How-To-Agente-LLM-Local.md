<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logos/snsi-horizontal-blanco.png">
    <img src="docs/logos/snsi-horizontal-color.png" alt="SNSI – San Nicolás Servicios de Ingeniería" width="420">
  </picture>
</p>

# HOWTO: Mi primer agente de IA local con Python + Pydantic

## Objetivo

Construir un agente de IA sencillo que se ejecuta **en tu propio equipo**, sin conexión a servicios en la nube, utilizando:

- **LM Studio**: el programa que ejecuta modelos de IA localmente.
- **Qwen 2.5 7B Instruct** o **Llama 3.2 3B Instruct**: el modelo de IA (LLM).
- **Python**: el lenguaje del programa.
- **Pydantic**: la librería que valida los datos (contratos).

Arquitectura:

```text
Usuario
   ↓  "¿Quién es el cliente 2?"
LLM (Qwen 2.5 / Llama 3.2)
   ↓  extrae el número: 2
Contrato (Pydantic)
   ↓  comprueba que 2 es un entero válido
Herramienta Python
   ↓  busca el cliente 2
Respuesta: "Ana García"
```

## Contenido

- **Parte 1 – Preparar el entorno:** Python, LM Studio, proyecto, dependencias y depuración en VS Code.
- **Parte 2 – Conceptos:** LLM y modelos, mensajes y roles, contrato, herramienta, la diferencia entre flujo de trabajo con LLM y agente, y las etapas y buenas prácticas para construirlos.
- **Parte 3 – El agente, nivel a nivel:** del agente básico (nivel 1) a la salida estructurada, los reintentos, varias herramientas, Tool Calling y evaluación, y qué hacer cuando un test falla.
- **Parte 4 – Solución de problemas.**

## Cómo usar esta guía: ejercicios y solución

Cada nivel se aprende en dos pasos: primero se **lee** en esta guía (idea, código completo, resultados y lecciones) y después se **practica** con su ejercicio, al final del nivel.

```text
ejercicios/   ← aquí trabajas: cada archivo tiene huecos marcados TODO [1], TODO [2]…
solucion/     ← los mismos archivos, resueltos y probados contra LM Studio (el código de esta guía)
tests/        ← un test de verificación por nivel: dice qué TODO falta o está mal
```

### Qué es un TODO

Del inglés *"to do"* ("por hacer"): es cada **hueco** que hay que completar en un ejercicio. Los huecos están numerados (`TODO [1]`, `TODO [2]`…) y cada uno trae un comentario con lo que hay que hacer y una pista. Un hueco tiene una de estas formas:

| Lo que hay en el hueco | Qué significa | Qué hacer |
| --- | --- | --- |
| `pass` dentro de una clase | La clase está vacía: le faltan sus campos | Sustituir `pass` por los campos |
| `raise NotImplementedError("Completa el TODO [n]")` | La función está sin terminar: el programa se detiene ahí con ese aviso | Sustituir esa línea por el código |
| Un valor provisional (`client = None`, `TOOLS = []`) | Falta el valor de verdad | Cambiar el valor |
| Solo el comentario del TODO | Falta añadir una o varias líneas | Escribir el código debajo del comentario |

Tres reglas:

- **No cambiar los nombres** de clases, funciones y variables: los tests los buscan por su nombre.
- **Completar en orden:** un TODO puede usar el anterior.
- Los comentarios del TODO se pueden dejar o borrar: no cambian nada.

Cuando un test falla, su mensaje empieza por el número del TODO que hay que revisar (ver el ejemplo, más abajo).

### Los pasos de cada nivel

| Paso | Qué hacer | Comando (ejemplo del nivel 1) |
| --- | --- | --- |
| **[1]** | Leer el nivel en esta guía | – |
| **[2]** | Completar los `TODO` del ejercicio, en orden | – |
| **[3]** | Comprobar el código. Cada fallo indica qué TODO revisar. Cuando pase, guardar el avance con un commit | `pytest tests/test_nivel_01.py -v` y `git commit -am "nivel 1: TODO [1]"` (ver [Trabajar con git](#trabajar-con-git-guardar-comparar-y-empezar-de-nuevo)) |
| **[4]** | Ejecutarlo con el modelo | `python ejercicios/01_agente_basico.py` |
| **[5]** | Comparar con la solución | `solucion/01_agente_basico.py` |

- Cada ejercicio es **independiente**: lo de los niveles anteriores ya viene resuelto y solo se completa lo nuevo.
- Los tests de verificación usan un **cliente falso** del modelo: comprueban que la llamada al LLM está bien armada **sin necesidad de LM Studio**. Los marcados `llm` sí llaman al modelo real, y se saltan (`SKIPPED`) si el servidor no está encendido.
- `pytest -v --solucion` ejecuta los mismos tests sobre `solucion/`: sirve para comprobar que el entorno funciona.

### Ejemplo: cómo completar un TODO

Los pasos [2] y [3] con los dos primeros TODO del nivel 1 (`ejercicios/01_agente_basico.py`). Se puede leer ahora y practicar cuando el entorno esté listo (*Parte 1*).

**TODO [1], antes** (un `pass`):

```python
# TODO [1] Contrato: define lo que acepta la herramienta.
#   Un único campo, id_cliente, de tipo int.
#   Pista: los campos se declaran como atributos con su tipo:  nombre: tipo
class BuscarClienteInput(BaseModel):
    pass
```

**TODO [1], después:** se sustituye `pass` por el campo que pide el comentario:

```python
class BuscarClienteInput(BaseModel):
    id_cliente: int
```

**TODO [2], antes** (un `raise NotImplementedError`):

```python
# TODO [2] Herramienta: busca el cliente en el diccionario.
#   - Recibe un BuscarClienteInput (input_data), no un número suelto.
#   - Devuelve el nombre del cliente o "Cliente no encontrado" si no existe.
#   Pista: dict.get(clave, valor_por_defecto)
def buscar_cliente(input_data):

    clientes = {
        1: "Juan Pérez",
        2: "Ana García",
        3: "Pedro López"
    }

    raise NotImplementedError("Completa el TODO [2]")
```

**TODO [2], después:** se sustituye la línea `raise ...` por el código, usando la pista:

```python
def buscar_cliente(input_data):

    clientes = {
        1: "Juan Pérez",
        2: "Ana García",
        3: "Pedro López"
    }

    return clientes.get(input_data.id_cliente, "Cliente no encontrado")
```

**Comprobar solo esos TODO.** Con `-k` se ejecutan solo los tests cuyo nombre contiene ese texto:

```bash
pytest tests/test_nivel_01.py -v -k "todo_1 or todo_2"
```

Antes de completarlos:

```text
tests/test_nivel_01.py::test_todo_1_contrato_acepta_un_numero FAILED     [ 25%]
tests/test_nivel_01.py::test_todo_1_contrato_rechaza_texto FAILED        [ 50%]
tests/test_nivel_01.py::test_todo_2_herramienta_encuentra_cliente FAILED [ 75%]
tests/test_nivel_01.py::test_todo_2_herramienta_cliente_inexistente FAILED [100%]
...
E       AssertionError: TODO [1]: el contrato BuscarClienteInput necesita el campo id_cliente
...
E       NotImplementedError: Completa el TODO [2]
...
======================= 4 failed, 4 deselected in 1.22s =======================
```

Después:

```text
tests/test_nivel_01.py::test_todo_1_contrato_acepta_un_numero PASSED     [ 25%]
tests/test_nivel_01.py::test_todo_1_contrato_rechaza_texto PASSED        [ 50%]
tests/test_nivel_01.py::test_todo_2_herramienta_encuentra_cliente PASSED [ 75%]
tests/test_nivel_01.py::test_todo_2_herramienta_cliente_inexistente PASSED [100%]
======================= 4 passed, 4 deselected in 0.86s =======================
```

(`4 deselected` son los tests de los TODO [3] y [4], que `-k` dejó fuera). Sin `-k`, el nivel completo da `4 failed, 4 passed`: los fallos son los de los TODO [3] y [4], y es lo esperado hasta completarlos.

### Trabajar con git: guardar, comparar y empezar de nuevo

El progreso se guarda en la rama de trabajo `mi-solucion` (se crea en el Paso 3) y `main` queda intacta como punto de partida. Todos los comandos se ejecutan desde la carpeta de la copia.

| Paso | Qué hacer | Comando |
| --- | --- | --- |
| **[1]** | Crear la rama de trabajo (una sola vez, si no se creó en el Paso 3) | `git switch -c mi-solucion` |
| **[2]** | Por cada TODO: completarlo, comprobarlo y guardar el avance | ver el ejemplo de abajo |
| **[3]** | Subir la rama a GitHub (solo si la copia se hizo con la plantilla) | `git push -u origin mi-solucion` la primera vez; después basta `git push` |
| **[4]** | Comparar con la solución, al terminar un nivel o si hay un atasco | `git diff --no-index ...` (ver abajo) |

**Ejemplo del paso [2]**, con el TODO [1] del nivel 1:

```bash
pytest tests/test_nivel_01.py -v -k todo_1
git commit -am "nivel 1: TODO [1] contrato"
```

El commit se hace solo cuando los tests del TODO pasan. Un commit por TODO deja un historial del progreso, que se ve con `git log --oneline`.

**Comparar con la solución** (paso [4]):

```bash
git diff --no-index ejercicios/01_agente_basico.py solucion/01_agente_basico.py   # un nivel
git diff --no-index ejercicios solucion                                           # todos
```

Las líneas con `-` son del ejercicio y las líneas con `+` son de la solución. Además del código, aparecen como diferencias la cabecera del ejercicio y los comentarios de los `TODO`, que la solución no tiene.

**Empezar de nuevo.** Hay dos opciones:

```bash
# Opción A: un solo archivo vuelve a su estado original
git restore --source main ejercicios/01_agente_basico.py

# Opción B: una rama nueva desde cero (la rama anterior se conserva)
git switch -c intento-2 main
```

Antes de la opción B, hay que guardar los cambios con un commit (o descartarlos con `git restore .`): git no cambia de rama si hay cambios sin guardar que se perderían.

`venv/` y `tienda.db` (la base de datos del nivel 6) no se guardan en git: están en `.gitignore`.

### Usar un asistente de IA como tutor

Los ejercicios se pueden resolver con ayuda de Claude, Copilot u otro asistente, usándolo como **tutor**: que dé pistas, no que complete los `TODO`. Si los completa él, los tests quedan en verde, pero no se aprende a construir el agente.

El repositorio incluye un archivo `AGENTS.md` (y un `CLAUDE.md` que lo carga, para Claude Code) que les indica a los asistentes que guíen con pistas en lugar de dar la solución.

| Paso | Qué hacer |
| --- | --- |
| **[1]** | Intentar el `TODO` sin ayuda, con su comentario y su pista |
| **[2]** | Si hay un atasco, pedir una **pista**, no la solución |
| **[3]** | Cuando pase el test, pedir una **revisión** del código |
| **[4]** | Ejecutar el archivo con LM Studio para verlo funcionar con el modelo real |
| **[5]** | Al final, comparar con `solucion/` (ver *Trabajar con git*) |

**Ejemplos de lo que se le puede pedir:**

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

**Evitar:** pedir "completa todos los TODO del nivel", aceptar código que no se sabría explicar línea por línea, o pedir que copie el archivo de `solucion/`.

## Archivos del proyecto

Los archivos `.py` están numerados en el orden en que se usan en la guía. El número coincide con el **nivel**. Cada uno está dos veces: resuelto en `solucion/` y con huecos en `ejercicios/`; su test de verificación es `tests/test_nivel_XX.py`:

| Archivo                        | Nivel | Para qué sirve                                                               | Sección |
| ------------------------------ | ----- | ----------------------------------------------------------------------------- | -------- |
| `requirements.txt`           | –    | Librerías de Python necesarias                                               | Paso 4   |
| `00_probar_conexion.py`      | 0     | Comprueba que Python se conecta con LM Studio                                 | Paso 5   |
| `01_agente_basico.py`        | 1     | **Agente básico**: extrae el número, valida y busca el cliente        | Parte 3  |
| `02_salida_estructurada.py`  | 2     | El modelo responde en JSON según el contrato                                 | Parte 3  |
| `03_reintento_validacion.py` | 3     | Si la respuesta no cumple el contrato, se reenvía el error al modelo         | Parte 3  |
| `04_varias_herramientas.py`  | 4     | El LLM elige entre tres herramientas, cada una con su contrato                | Parte 3  |
| `05_tool_calling.py`         | 5     | Tool Calling: el modelo pide herramientas (`tools=`) y redacta la respuesta | Parte 3  |
| `06_datos_reales.py`         | 6     | Las herramientas consultan una base de datos SQLite                    | Parte 3  |
| `tienda.db`                  | 6     | Base de datos SQLite (la crea `06_datos_reales.py` la primera vez, en su misma carpeta) | Parte 3  |
| `07_tests_evaluacion.py`     | 7     | Tests unitarios y evaluación del agente con `pytest`                   | Parte 3  |
| `pytest.ini`                 | –    | Configuración de pytest (carpeta `tests/`, archivo del nivel 7 y marca `llm`) | Parte 3  |
| `solucion/conftest.py`       | 7     | Añade al final de pytest el resumen con el porcentaje de aciertos (copia en `ejercicios/`) | Parte 3  |
| `08_llm_as_judge.py`         | 8     | Un modelo (DeepSeek R1) juzga las respuestas del agente                | Parte 3  |
| `tests/conftest.py`          | –    | Carga tu archivo en los tests de verificación y simula el modelo (cliente falso) | – |
| `AGENTS.md` y `CLAUDE.md`    | –    | Instrucciones para que los asistentes de IA actúen como tutores                | Usar un asistente de IA como tutor |

---

# Parte 1 – Preparar el entorno

## Requisitos de hardware

|       | Mínimo            | Recomendado                       |
| ----- | ------------------ | --------------------------------- |
| CPU   | Intel i5 / Ryzen 5 | Intel i7 / Ryzen 7 / Snapdragon X |
| RAM   | 8 GB               | 16 GB o más                      |
| Disco | 10 GB libres (niveles 0 a 7) | SSD con 15 GB libres (curso completo) |

El curso completo usa dos modelos: Qwen 2.5 7B Instruct como agente (~4,7 GB) y, en el nivel 8, DeepSeek R1 Distill Qwen 14B como juez (~8,4 GB). Juntos ocupan unos 13 GB; con 10 GB libres alcanza para los niveles 0 a 7.

La RAM decide qué modelo conviene usar:

| RAM          | Modelo recomendado             | Descarga (Q4_K_M) |
| ------------ | ------------------------------ | ----------------- |
| 8 GB         | Llama 3.2 3B Instruct          | ~2 GB             |
| 16 GB o más | **Qwen 2.5 7B Instruct** | ~4,7 GB           |

**Si el equipo lo permite, usa Qwen 2.5 7B Instruct.** Llama 3.2 3B consume pocos recursos, pero en las pruebas de esta guía no fue fiable siguiendo instrucciones (ver *Parte 3, nivel 1 – Resultados de las pruebas*).

---

## Paso 1 – Instalar Python

Verificar la instalación:

```bash
python --version
```

Resultado esperado:

```text
Python 3.10+
```

Si no está instalado, descargarlo desde https://www.python.org/downloads/

> **Importante:** durante la instalación, activar la opción **Add Python to PATH**.

---

## Paso 2 – Instalar LM Studio

**LM Studio** es una aplicación de escritorio que ejecuta modelos de IA en tu equipo, con una interfaz de chat similar a ChatGPT. Además ofrece una API compatible con la de OpenAI, que es la que usaremos desde Python.

### 2.1 Descargar e instalar

Descargar desde:

https://lmstudio.ai/download?arch=arm64&version=0.4.30

Este enlace corresponde a la versión **ARM64** (equipos con procesador Snapdragon). En equipos Intel o AMD, elegir la versión **x64** en https://lmstudio.ai/download

> **Nota:** la página principal (https://lmstudio.ai) ahora destaca **LM Studio Bionic**, una aplicación de agente distinta. No la descargues para esta guía (ver *Parte 4 – Solución de problemas*).

Instalar normalmente. Al abrir la aplicación aparecerá una interfaz de chat.

### 2.2 Descargar un modelo

Abrir **Model Search** (o *Discover*, según la versión) y buscar:

```text
Qwen 2.5 7B Instruct
```

o, en equipos con 8 GB de RAM:

```text
Llama 3.2 3B Instruct
```

Otras opciones ligeras: *Qwen 2.5 3B Instruct* o *Phi-3 Mini*.

Al descargar, elegir la versión **Q4_K_M**.

### 2.3 Cargar y probar el modelo

1. Seleccionar el modelo en la parte superior (**Load Model**) y esperar a que termine la carga.
2. En el chat, enviar:

```text
Hola
```

Si el modelo responde, la instalación funciona.

### 2.4 Activar el servidor API

Para usar el modelo desde Python hay que encender el servidor:

1. En la barra lateral izquierda, abrir **Model Server**.
2. Activar el interruptor de estado (Status / Start Server) hasta que indique **Running**.
3. Si no hay ningún modelo cargado, cargarlo desde ese mismo panel.

El servidor queda disponible en:

```text
http://localhost:1234
```

Para comprobarlo, abrir en el navegador:

```text
http://localhost:1234/v1/models
```

Debe aparecer el modelo cargado con su **identificador**, por ejemplo:

```text
qwen2.5-7b-instruct-1m
```

Ese identificador es el que se usa en `model=` desde Python. Puede variar ligeramente según la versión descargada (por ejemplo `qwen2.5-7b-instruct`).

> **Nota (LM Studio 0.4.30):** la opción *Settings → Developer* **no** enciende el servidor; solo muestra opciones avanzadas (*Developer mode* puede quedar en ON). La opción *Enable Local LLM Service (headless)* es opcional: mantiene el servidor activo aunque se cierre la aplicación.

---

## Paso 3 – Copiar el proyecto y crear el entorno virtual

El proyecto es una **plantilla** de GitHub: cada alumno trabaja en su propia copia. Se necesita **git**. Hay dos caminos:

| Camino | Para quién | Cómo |
| --- | --- | --- |
| **Plantilla** (recomendado) | Con cuenta en GitHub, para guardar el progreso en la nube | En la [página del repositorio](https://github.com/cristiancitofx/how-to-agente-ia-local-python-x), pulsar **Use this template → Create a new repository**, ponerle un nombre y clonar la copia: `git clone https://github.com/<tu-usuario>/<tu-repositorio>.git` |
| **Clonar directamente** | Para practicar solo en el computador | `git clone https://github.com/cristiancitofx/how-to-agente-ia-local-python-x.git` |

Con la plantilla, la copia es un **repositorio nuevo e independiente**: los cambios no afectan al original.

Entrar en la carpeta de la copia:

```bash
cd <tu-repositorio>
```

Crear y activar el entorno virtual:

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / Mac**

```bash
python3 -m venv venv
source venv/bin/activate
```

Debe verse `(venv)` al inicio de la línea de comandos.

Por último, crear la **rama de trabajo**, donde se guardará el progreso de los ejercicios (`main` queda intacta como punto de partida):

```bash
git switch -c mi-solucion
```

Cómo guardar cada avance con un commit, comparar con la solución o empezar de nuevo: ver [Trabajar con git](#trabajar-con-git-guardar-comparar-y-empezar-de-nuevo), al principio de esta guía.

---

## Paso 4 – Instalar las dependencias

Con `(venv)` activo, instalar las librerías del archivo `requirements.txt` (ya incluido en el proyecto):

```text
# Contratos y validación (todos los ejemplos)
pydantic>=2.14

# LM Studio (API compatible con OpenAI): todos los archivos .py
openai>=3.66

# Tests y evaluación (nivel 7)
pytest>=9.2
```

Instalar:

```bash
pip install -r requirements.txt
```

Comprobar:

```bash
pip list
```

Deben aparecer `pydantic`, `openai` y `pytest`.

> **Importante:** el entorno virtual tiene **sus propias librerías**, separadas del Python del sistema. Si aparece `ModuleNotFoundError`, comprobar que `(venv)` está activo y volver a ejecutar `pip install -r requirements.txt`.

---

## Paso 5 – Probar la conexión desde Python (nivel 0)

Archivo `solucion/00_probar_conexion.py`:

```python
from openai import OpenAI


# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"

# Conexión al servidor local de LM Studio (Model Server, puerto 1234)
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)


def preguntar(texto):
    # Envía un mensaje al modelo y devuelve el texto de su respuesta
    response = client.chat.completions.create(
        model=MODELO,
        messages=[
            {
                "role": "user",
                "content": texto
            }
        ]
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    print(preguntar("Capital de España ?"))
```

Ejecutar (con el servidor en **Running**):

```bash
python solucion/00_probar_conexion.py
```

Resultado esperado (el texto exacto puede variar):

```text
La capital de España es Madrid.
```

¿Qué hace cada parte?

| Código                                 | Qué hace                                                                                                                                       |
| --------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `from openai import OpenAI`           | Usa la librería de OpenAI. LM Studio imita la API de OpenAI, así que sirve para hablar con el modelo local sin conexión a internet           |
| `base_url="http://localhost:1234/v1"` | Envía las peticiones al servidor de LM Studio en tu equipo, no a OpenAI                                                                        |
| `api_key="lm-studio"`                 | La librería exige una clave, pero LM Studio no la comprueba: es un texto de relleno                                                            |
| `MODELO = "qwen2.5-7b-instruct-1m"`   | El identificador del modelo en LM Studio (ver paso 2.4). Si se indica un modelo descargado pero no cargado, LM Studio lo carga automáticamente |
| `def preguntar(texto)`                | Envía un texto al modelo y devuelve su respuesta. Al estar en una función, los tests pueden usarla                                              |
| `messages=[...]`                      | La conversación (ver *Concepto 2: Mensajes y roles*)                                                                                         |
| `response.choices[0].message.content` | El texto de la respuesta                                                                                                                        |
| `if __name__ == "__main__":`          | La pregunta solo se hace al ejecutar el archivo, no cuando otro archivo (un test) lo importa. Todos los niveles siguen esta forma (ver nivel 7)  |

### Ejercicio del nivel 0

Archivo: `ejercicios/00_probar_conexion.py`. Lo de los niveles anteriores ya viene resuelto: solo se completa lo nuevo.

| TODO | Qué completar |
| --- | --- |
| **[1]** | Crear `client` con `base_url` y `api_key` |
| **[2]** | Enviar el texto al modelo con `client.chat.completions.create(...)`: `model=MODELO` y un mensaje `user` |
| **[3]** | Devolver el texto de la respuesta: `response.choices[0].message.content` |

```bash
pytest tests/test_nivel_00.py -v     # comprueba los TODO; cada fallo dice cuál revisar
python ejercicios/00_probar_conexion.py
```

Cuando pasen los tests, comparar con `solucion/00_probar_conexion.py`.

Este nivel no tiene sección *Lecciones*: solo comprueba la conexión. Los tests marcados `llm` necesitan el servidor de LM Studio en **Running**.

## Paso 6 – Ver las variables mientras se ejecuta (depurar en VS Code)

Este paso es opcional, pero muy útil para entender los niveles: permite **pausar el programa** y ver el valor de cada variable (`messages`, `respuesta`, `texto`...) en ese momento.

Se necesitan las extensiones **Python** y **Python Debugger** de Microsoft (se instalan desde el panel de extensiones de VS Code, `Ctrl+Shift+X`).

### 6.1 Elegir el entorno virtual

`Ctrl+Shift+P` → **Python: Select Interpreter** → elegir el que contiene `venv`. Así VS Code usa las librerías instaladas en el paso 4.

### 6.2 Poner un punto de parada (*breakpoint*)

Hacer clic a la izquierda del número de línea: aparece un **punto rojo** 🔴. El programa se detendrá **antes** de ejecutar esa línea.

Por ejemplo, en `solucion/01_agente_basico.py` (o en tu ejercicio), en la línea:

```python
try:
    id_cliente = int(texto)
```

Al detenerse ahí se ve qué devolvió exactamente el modelo en `texto`, antes de convertirlo en número.

### 6.3 Ejecutar en modo depuración

Pulsar `F5` → **Python Debugger** → **Python File**. Si el programa pide una pregunta (`input`), se escribe en la terminal. Al llegar al punto rojo, el programa se pausa y la línea queda resaltada en amarillo.

### 6.4 Ver las variables

```text
┌─ RUN AND DEBUG ─────────────┐ ┌─ editor ──────────────────────────────────┐
│ ▼ VARIABLES                 │ │                                           │
│   ▼ Locals                  │ │ 🔴 ➜ id_cliente = int(texto)  ◄── pausado │
│       pregunta: '¿Quién...' │ │                                           │
│       texto: '2'            │ │                                           │
│     ▶ respuesta: ...        │ └───────────────────────────────────────────┘
│ ▼ WATCH                     │ ┌─ DEBUG CONSOLE ───────────────────────────┐
│     len(texto): 1           │ │ > respuesta.usage.total_tokens            │
│                             │ │ 84                                        │
└─────────────────────────────┘ └───────────────────────────────────────────┘
```

| Dónde | Qué hace | Ejemplo |
|---|---|---|
| Panel **VARIABLES** | Muestra todas las variables. Las que tienen ▶ se despliegan | `respuesta` → `choices` → `0` → `message` → `content` |
| Pasar el ratón sobre una variable | Muestra su valor en una ventanita | Sobre `texto` en el editor |
| Panel **WATCH** (botón **+**) | Sigue una expresión en cada pausa | `len(messages)` |
| **DEBUG CONSOLE** (pestaña inferior) | Ejecuta Python con las variables del momento | `print(respuesta.model_dump_json(indent=2))` |

### 6.5 Avanzar

| Tecla | Acción |
|---|---|
| `F5` | Continuar hasta el siguiente punto rojo |
| `F10` | Ejecutar la línea actual y pasar a la siguiente |
| `F11` | Entrar dentro de una función (por ejemplo, `buscar_cliente`) |
| `Shift+F5` | Detener el programa |

### 6.6 Qué mirar en cada nivel

| Nivel | Punto rojo en la línea | Qué se ve |
|---|---|---|
| 1 | `id_cliente = int(texto)` | El texto exacto que devolvió el modelo |
| 2 | La validación con `model_validate_json` | El JSON generado con el esquema |
| 3 | `texto = respuesta.choices[0].message.content.strip()` | En WATCH, `len(messages)`: crece 2, 4, 6 en cada intento |
| 4 | `entrada = contrato(**decision.model_dump(exclude={"herramienta"}))` | Qué contrato eligió Pydantic (`decision`) |
| 5 | `mensaje = respuesta.choices[0].message` | Desplegar `mensaje.tool_calls`: las herramientas que pide el modelo en cada vuelta |

### 6.7 Alternativa: ejecutar por celdas (Jupyter)

Para experimentar sin volver a ejecutar todo el programa, el código se puede dividir en **celdas** que comparten las variables (el "kernel" de Python):

1. Instalar la extensión **Jupyter** de Microsoft y, con `(venv)` activo, `pip install ipykernel`.
2. Escribir `# %%` al comienzo de cada trozo de código.
3. Pulsar **Run Cell**, que aparece sobre cada `# %%`. Se abre la **Interactive Window**.
4. En la barra superior de esa ventana, el botón **Variables** muestra todas las variables en una tabla.

```python
# %%
from openai import OpenAI
# ... todo el código hasta las funciones ...

# %%
pregunta = "Dame el saldo y los pedidos del cliente 2"   # en lugar de input()
respuesta_final = agente(pregunta)
```

`input()` es poco cómodo en la Interactive Window: conviene escribir la pregunta directamente en el código, como en el ejemplo.

| Quieres... | Usa |
|---|---|
| Ver qué pasa dentro de un bucle o una función, paso a paso | El depurador (6.2 a 6.5) |
| Cambiar la pregunta y repetir sin ejecutar todo de nuevo | Celdas de Jupyter (6.7) |

---

# Parte 2 – Conceptos

## Concepto 1: LLM y modelos

El **LLM** (modelo de lenguaje) es la pieza que entiende el lenguaje natural. En esta guía se usa para extraer el número de cliente de una pregunta como "¿Quién es el cliente 2?".

### Llama 3.2 vs llama-3.2-3b-instruct

**Llama 3.2** es una **familia** de modelos de Meta, con varios tamaños:

| Modelo                               | Tamaño                       | Qué hace              |
| ------------------------------------ | ----------------------------- | ---------------------- |
| Llama 3.2 **1B**               | 1.000 millones de parámetros | Solo texto, muy ligero |
| Llama 3.2 **3B**               | 3.000 millones                | Solo texto             |
| Llama 3.2 **11B / 90B Vision** | Mucho más grandes            | Texto e imágenes      |

**`llama-3.2-3b-instruct`** es el nombre completo de una versión concreta:

- **3b**: el tamaño de 3.000 millones de parámetros.
- **instruct**: está entrenado para **seguir instrucciones y conversar**. La versión "base", sin "instruct", solo sabe continuar un texto y no sirve bien para chatear.

### Qwen 2.5 7B Instruct

Modelo de Alibaba, recomendado en esta guía para equipos con 16 GB de RAM o más:

|                      | Llama 3.2 3B Instruct       | Qwen 2.5 7B Instruct     |
| -------------------- | --------------------------- | ------------------------ |
| Parámetros          | 3.000 millones              | 7.000 millones           |
| Descarga (Q4_K_M)    | ~2 GB                       | ~4,7 GB                  |
| RAM en uso           | ~2–3 GB                    | ~5–6 GB                 |
| Velocidad            | Rápido                     | Aproximadamente la mitad |
| Seguir instrucciones | Poco fiable en este ejemplo | Fiable en este ejemplo   |

### Nombre del modelo en el código

En `model=` se usa el **identificador** que muestra LM Studio (ver paso 2.4):

| Modelo                | Identificador en LM Studio                             |
| --------------------- | ------------------------------------------------------ |
| Llama 3.2 3B Instruct | `llama-3.2-3b-instruct`                              |
| Qwen 2.5 7B Instruct  | `qwen2.5-7b-instruct-1m` (o `qwen2.5-7b-instruct`) |

### La API depende del programa, no del modelo

Qwen, Llama o Phi se usan exactamente igual dentro de LM Studio: solo cambia el identificador en `model=`. Lo que define la API es el programa que ejecuta el modelo. LM Studio ofrece una API **compatible con la de OpenAI** en `http://localhost:1234/v1` (documentación: https://lmstudio.ai/docs). Por eso el mismo código también serviría con otros servicios compatibles, cambiando `base_url`, `api_key` y `model`.

Las características de cada modelo (tamaño de contexto, idiomas, para qué es bueno) se consultan en su ficha (*model card*), en LM Studio o en https://huggingface.co

### Temperatura

`temperature` controla **cuánta aleatoriedad** usa el modelo al elegir cada palabra de la respuesta:

| Valor                     | Comportamiento                                                           | Útil para                                              |
| ------------------------- | ------------------------------------------------------------------------ | ------------------------------------------------------- |
| **0**               | Elige siempre la palabra más probable: respuestas estables y repetibles | Extraer datos, clasificar, responder en un formato fijo |
| **~0,7** (habitual) | A veces elige opciones menos probables                                   | Conversación natural                                   |
| **1 o más**        | Más variada y creativa, pero más propensa a errores                    | Ideas, textos creativos                                 |

En esta guía se usa `temperature=0`, porque el modelo solo debe devolver un número.

La temperatura no es parte del modelo: la aplica el programa (LM Studio) al elegir las palabras, así que funciona con cualquier modelo de chat. Se indica en la llamada:

```python
client.chat.completions.create(model=..., messages=..., temperature=0)
```

> **Ojo:** `temperature=0` hace las respuestas estables, pero **no** garantiza que sean correctas. Un modelo que se equivoca seguirá equivocándose de la misma forma.

---

## Concepto 2: Mensajes y roles

Para hablar con un LLM desde Python se envía una **lista de mensajes**, llamada `messages`. Cada mensaje es un diccionario con dos campos:

```python
{
    "role": "user",        # quién habla
    "content": "Hola"      # qué dice
}
```

### Los roles

| Rol           | Quién habla    | Para qué sirve                                                                                                                             |
| ------------- | --------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `system`    | El programador  | Instrucciones generales: qué tarea hacer, cómo comportarse, en qué formato responder. Normalmente va primero y el usuario final no lo ve |
| `user`      | El usuario      | Las preguntas o peticiones                                                                                                                  |
| `assistant` | El modelo       | Las respuestas del modelo. Se envían de vuelta para que "recuerde" la conversación, o se escriben a mano como ejemplos                    |
| `tool`      | Una herramienta | El resultado de una herramienta. Se usa en *Tool Calling* (ver *Parte 3, nivel 5*)                                                      |

### El modelo no tiene memoria

Cada llamada al modelo es **independiente**: no recuerda nada de llamadas anteriores. La "memoria" de una conversación consiste en **volver a enviar todos los mensajes anteriores**, incluidas sus propias respuestas con el rol `assistant`:

```python
# client creado como en el Paso 5
MODELO = "qwen2.5-7b-instruct-1m"

messages = [
    {"role": "system", "content": "Eres un asistente de geografía."},
    {"role": "user", "content": "¿Capital de España?"}
]

r1 = client.chat.completions.create(model=MODELO, messages=messages)
respuesta1 = r1.choices[0].message.content      # "La capital de España es Madrid."

# Se añade la respuesta del modelo y la nueva pregunta al historial
messages.append({"role": "assistant", "content": respuesta1})
messages.append({"role": "user", "content": "¿Y la de Brasil?"})

r2 = client.chat.completions.create(model=MODELO, messages=messages)
# "¿Y la de Brasil?" sólo tiene sentido gracias al historial
# → "La capital de Brasil es Brasilia..."
```

Así funcionan por dentro ChatGPT y los agentes: en cada turno se envía la conversación completa. Por eso las conversaciones muy largas consumen más memoria y tardan más.

> **Error frecuente:** enviar dos mensajes `user` seguidos en la misma lista **no** son dos interacciones. El modelo los lee como un solo turno y da **una sola respuesta**. Para obtener dos respuestas hay que hacer dos llamadas.

### Ejemplos escritos a mano (few-shot)

Se pueden añadir mensajes `assistant` escritos por el programador para mostrar al modelo cómo debe responder:

```python
messages=[
    # 1. system: la tarea
    {"role": "system", "content": "Extrae únicamente el número del cliente. Responde sólo el número."},

    # 2. Ejemplos escritos a mano (few-shot)
    {"role": "user", "content": "¿Quién es el cliente 7?"},
    {"role": "assistant", "content": "7"},
    {"role": "user", "content": "Datos del cliente número 15"},
    {"role": "assistant", "content": "15"},

    # 3. user: la pregunta real
    {"role": "user", "content": pregunta}
]
```

Los mensajes `assistant` de los ejemplos **no los escribió el modelo**. El modelo ve una conversación "falsa" en la que ya respondió dos veces sólo con el número, y tiende a seguir el mismo patrón. Esta técnica se llama **few-shot** (aprendizaje con pocos ejemplos).

### Cómo viajan los mensajes

Una llamada al modelo tiene siempre **tres pasos**: enviar, recuperar y (si la conversación sigue) añadir al historial.

```text
 ┌──────────────────────────┐                        ┌──────────────────────────┐
 │      Programa Python     │                        │   LM Studio (servidor)   │
 │                          │  [1] ENVIAR            │   localhost:1234         │
 │  client.chat.completions │ ─────────────────────► │                          │
 │        .create(          │   model                │   convierte los mensajes │
 │          model=...,      │   messages [...]       │   en texto para el       │
 │          messages=...,   │   temperature          │   modelo                 │
 │          temperature=0)  │                        │          │               │
 │                          │                        │          ▼               │
 │                          │                        │   ┌──────────────┐       │
 │                          │                        │   │    Modelo    │       │
 │                          │                        │   │ (Qwen/Llama) │       │
 │                          │  [2] RECUPERAR         │   └──────────────┘       │
 │  respuesta.choices[0]    │ ◄───────────────────── │   genera la respuesta    │
 │    .message.content      │   choices [...]        │   palabra a palabra      │
 │                          │   usage                │                          │
 └──────────────────────────┘                        └──────────────────────────┘
          │
          ▼  [3] CONTINUAR (opcional)
   messages.append(respuesta)  →  messages.append(nueva pregunta)  →  volver a [1]
```

#### Paso 1 – Enviar: los parámetros de `create(...)`

```python
respuesta = client.chat.completions.create(
    model="qwen2.5-7b-instruct-1m",      # qué modelo responde
    messages=messages,                    # la conversación completa
    temperature=0,                        # aleatoriedad (0 = estable)
)
```

| Parámetro          | ¿Obligatorio? | Qué es                                                                  | Ejemplo                                   | Se usa en         |
| ------------------- | -------------- | ------------------------------------------------------------------------ | ----------------------------------------- | ----------------- |
| `model`           | Sí            | Identificador del modelo en LM Studio                                    | `"qwen2.5-7b-instruct-1m"`              | Todos los niveles |
| `messages`        | Sí            | Lista de mensajes `{"role", "content"}`                                | `[{"role": "user", "content": "Hola"}]` | Todos los niveles |
| `temperature`     | No             | Aleatoriedad, de 0 a 2 (ver *Concepto 1*)                              | `0`                                     | Niveles 1–4      |
| `max_tokens`      | No             | Máximo de *tokens* (trozos de palabra) que puede generar la respuesta | `200`                                   | –                |
| `response_format` | No             | Obliga a responder con un esquema JSON                                   | `{"type": "json_schema", ...}`          | Nivel 2           |
| `tools`           | No             | Lista de herramientas que el modelo puede pedir                          | `[{"type": "function", ...}]`           | Nivel 5           |

Por debajo, la librería `openai` convierte la llamada en una **petición HTTP** a `http://localhost:1234/v1/chat/completions`, con este JSON:

```json
{
  "model": "qwen2.5-7b-instruct-1m",
  "temperature": 0,
  "messages": [
    {"role": "system", "content": "Responde en una frase corta."},
    {"role": "user",   "content": "¿Capital de España?"}
  ]
}
```

#### Paso 2 – Recuperar: qué contiene la respuesta

Esta es la respuesta **real** que devolvió LM Studio para la petición anterior (resumida):

```json
{
  "id": "chatcmpl-6ofz8fs15d8arykkkc6m",
  "model": "qwen2.5-7b-instruct-1m",
  "choices": [
    {
      "index": 0,
      "finish_reason": "stop",
      "message": {
        "role": "assistant",
        "content": "Madrid."
      }
    }
  ],
  "usage": {
    "prompt_tokens": 26,
    "completion_tokens": 4,
    "total_tokens": 30
  }
}
```

Es un "árbol" de datos. Para llegar al texto hay que bajar por las ramas:

```text
respuesta
 ├── id                          "chatcmpl-6ofz..."   identificador de la llamada
 ├── model                       "qwen2.5-7b-..."     modelo que respondió
 ├── choices   (lista)
 │    └── [0]  (primera respuesta)
 │         ├── finish_reason     "stop"               por qué terminó
 │         └── message
 │              ├── role         "assistant"
 │              └── content      "Madrid."            ◄── EL TEXTO
 └── usage
      ├── prompt_tokens          26                   tokens enviados
      ├── completion_tokens      4                    tokens generados
      └── total_tokens           30
```

| Para obtener...                      | Se escribe                                     | Resultado         |
| ------------------------------------ | ---------------------------------------------- | ----------------- |
| El texto de la respuesta             | `respuesta.choices[0].message.content`       | `"Madrid."`     |
| El rol                               | `respuesta.choices[0].message.role`          | `"assistant"`   |
| Por qué terminó                    | `respuesta.choices[0].finish_reason`         | `"stop"`        |
| Cuántos tokens se usaron            | `respuesta.usage.total_tokens`               | `30`            |
| La respuesta completa (para depurar) | `print(respuesta.model_dump_json(indent=2))` | El JSON de arriba |

¿Por qué `choices[0]`? `choices` es una **lista** porque la API permite pedir varias respuestas alternativas a la vez. En esta guía siempre se pide una, así que se toma la primera: `[0]`.

`finish_reason` indica si la respuesta está completa:

| Valor            | Significado                                                        |
| ---------------- | ------------------------------------------------------------------ |
| `"stop"`       | El modelo terminó la respuesta por sí mismo ✅                   |
| `"length"`     | Se alcanzó `max_tokens` y la respuesta quedó **cortada** |
| `"tool_calls"` | El modelo pide usar una herramienta (nivel 5)                      |

Ejemplo real con `max_tokens=5` y la pregunta "Cuenta del 1 al 20": la respuesta fue `"Claro, aquí tienes"` con `finish_reason = "length"`. El modelo no llegó a escribir ningún número.

`usage` sirve para medir: cuantos más mensajes tiene el historial, más crece `prompt_tokens` y más tarda la respuesta.

#### Paso 3 – Continuar: el historial crece

Para seguir la conversación, se añaden a `messages` la respuesta del modelo (rol `assistant`) y el nuevo mensaje del usuario, y se vuelve a llamar a `create(...)` con la lista completa:

```text
Llamada 1                     Llamada 2                          Llamada 3
messages = [                  messages = [                       messages = [
  system                        system                             system
  user  "¿Capital de España?"   user      "¿Capital de España?"    user      ...
]                               assistant "Madrid."      ◄─ [3]    assistant ...
   │                            user      "¿Y la de Brasil?"       user      ...
   ▼                          ]                                    assistant "Brasilia." ◄─ [3]
 "Madrid."                       │                                 user      ...
                                 ▼                               ]
                               "Brasilia."
  2 mensajes                    4 mensajes                         6 mensajes
```

```python
texto = respuesta.choices[0].message.content                  # paso 2: recuperar
messages.append({"role": "assistant", "content": texto})       # paso 3: guardar la respuesta
messages.append({"role": "user", "content": "¿Y la de Brasil?"})  # paso 3: nueva pregunta
respuesta = client.chat.completions.create(model=MODELO, messages=messages)  # paso 1: enviar otra vez
```

Este mismo ciclo es el que usa el **reintento** del nivel 3: en lugar de una pregunta nueva, el mensaje `user` añadido es el error de validación.

#### Resumen

| Paso                          | Código                                                                    | Qué recordar                                              |
| ----------------------------- | -------------------------------------------------------------------------- | ---------------------------------------------------------- |
| **Paso 1** – Enviar    | `client.chat.completions.create(model=..., messages=..., temperature=0)` | Se envía **siempre la lista completa**              |
| **Paso 2** – Recuperar | `respuesta.choices[0].message.content`                                   | Comprobar `finish_reason` si la respuesta parece cortada |
| **Paso 3** – Continuar | `messages.append({"role": "assistant", ...})` y luego el nuevo `user`  | Sin este paso, el modelo "olvida" lo anterior              |

### Esquema completo de una petición

Este esquema reúne en un solo lugar **todo lo que se envía y se recibe** en una llamada al modelo. Es una referencia para consultar en cualquier nivel.

> `tools`, `tool_calls` y el rol `tool` se usan a partir del **nivel 5 (Tool Calling)**. En los niveles 1 a 4 basta con `model`, `messages` y `temperature`.

El ejemplo es la pregunta *"¿Cuánto debe el cliente 3?"*, ya en la segunda vuelta: el modelo pidió la herramienta `saldo_cliente` y el programa añadió su resultado.

```text
══════════════════════════ PETICIÓN (lo que envía Python) ══════════════════════════

client.chat.completions.create(
│
├── model ........... "qwen2.5-7b-instruct-1m"
├── temperature ..... 0
│
├── tools ─────────── lista de herramientas disponibles (opcional, nivel 5)
│    └── [0]
│         ├── type ............ "function"
│         └── function
│              ├── name ........ "saldo_cliente" ◄─────────────────────┐ (A)
│              ├── description . "Devuelve cuánto debe un cliente"     │
│              └── parameters .. esquema JSON del contrato Pydantic    │
│                                                                      │
└── messages ──────── la conversación completa, en orden               │
     │                                                                 │
     ├── { role: "system",    content: "Eres el asistente..." }        │
     ├── { role: "user",      content: "¿Cuánto debe el cliente 3?" }  │
     │                                                                 │
     ├── { role: "assistant",                                          │
     │     content: "",                                                │
     │     tool_calls: [                                               │
     │        { id: "abc123", ◄──────────────────────────┐ (B)         │
     │          type: "function",                        │             │
     │          function: { name: "saldo_cliente", ──────┼─────────────┘
     │                      arguments: '{"id_cliente":3}' }  ◄── texto JSON:
     │        } ]                                        │       se valida con el contrato
     │   }                                               │
     │                                                   │
     └── { role: "tool",                                 │
           tool_call_id: "abc123", ──────────────────────┘
           content: "Saldo pendiente: $320.50" }
)

══════════════════════════ RESPUESTA (lo que devuelve LM Studio) ══════════════════════

respuesta
└── choices[0]
     ├── finish_reason ... "tool_calls"  →  pide herramientas: ejecutarlas y volver a llamar
     │                     "stop"        →  respuesta final
     └── message
          ├── role ........ "assistant"
          ├── content ..... "El cliente 3 debe un saldo de $320.50."   (si es la respuesta final)
          └── tool_calls .. [...]                                      (si pide herramientas)
```

Las flechas marcan los campos que **deben coincidir**:

- **(A)** El `name` que el modelo pone en `tool_calls` debe ser el nombre de una de las `tools` que se le enviaron.
- **(B)** El `tool_call_id` del mensaje `tool` debe ser igual al `id` de la petición a la que responde. Así el modelo sabe qué resultado corresponde a cada petición cuando pide varias herramientas a la vez.

Qué campos lleva cada rol:

| Rol           | `content`                                  | Campos extra                                | Quién lo escribe |
| ------------- | -------------------------------------------- | ------------------------------------------- | ----------------- |
| `system`    | Instrucciones                                | –                                          | El programador    |
| `user`      | La pregunta                                  | –                                          | El usuario        |
| `assistant` | La respuesta (o vacío si pide herramientas) | `tool_calls`: las herramientas que pide   | El modelo         |
| `tool`      | El resultado de la herramienta               | `tool_call_id`: a qué petición responde | El programa       |

---

## Concepto 3: Contrato

Un **contrato** define qué datos acepta una herramienta. Se crea con Pydantic:

```python
from pydantic import BaseModel

class BuscarClienteInput(BaseModel):
    id_cliente: int
```

Significa:

```text
La herramienta buscar_cliente() sólo acepta un campo
llamado id_cliente cuyo valor sea un número entero.

Por ejemplo:

{
    "id_cliente": 1
}
```

Antes de llamar a la herramienta, Pydantic comprueba los datos (normalmente los que generó el LLM). Si la IA genera algo incorrecto, el error se detecta **antes** de ejecutar la herramienta.

### Contrato flexible vs estricto

"Sólo acepta" es una simplificación. Con `int`, Pydantic es flexible por defecto:

| Entrada                              | Con `int`                           | Con `StrictInt` + `extra: forbid` |
| ------------------------------------ | ------------------------------------- | ------------------------------------- |
| `{"id_cliente": 1}`                | ✅ Válido                            | ✅ Válido                            |
| `{"id_cliente": "1"}`              | ✅ Se **convierte** a `1`     | ❌ Error                              |
| `{"id_cliente": 1, "nombre": "x"}` | ✅ El campo extra se **ignora** | ❌ Error                              |
| `{"id_cliente": "abc"}`            | ❌ Error                              | ❌ Error                              |
| `{}`                               | ❌ Error: falta el campo              | ❌ Error                              |

Para que el contrato sea estricto de verdad:

```python
from pydantic import BaseModel, StrictInt

class BuscarClienteInput(BaseModel):
    model_config = {"extra": "forbid"}  # rechaza campos extra
    id_cliente: StrictInt               # rechaza "1" como texto
```

### Ejercicio: forzar un error de contrato

Con la versión estricta, probar:

```python
BuscarClienteInput(id_cliente="2")
```

Resultado: error de validación (`ValidationError`), porque `"2"` es texto y no un entero.

---

## Concepto 4: Herramienta

Una **herramienta** es una **función normal de Python** que hace un trabajo concreto y fiable. **No utiliza IA.**

```python
def buscar_cliente(input_data):

    clientes = {
        1: "Juan Pérez",
        2: "Ana García",
        3: "Pedro López"
    }

    return clientes.get(
        input_data.id_cliente,
        "Cliente no encontrado"
    )
```

`buscar_cliente()` recibe un número de cliente y devuelve su nombre. En un programa real podría consultar una base de datos o una API.

En un agente de IA, el trabajo se reparte así:

| Pieza                            | Qué hace                              | Ejemplo en esta guía                          |
| -------------------------------- | -------------------------------------- | ---------------------------------------------- |
| **LLM**                    | Entiende lenguaje natural              | De "¿Quién es el cliente 2?" extrae el `2` |
| **Contrato** (Pydantic)    | Comprueba que los datos sean correctos | Verifica que `2` es un entero                |
| **Herramienta** (función) | Realiza la acción real                | Busca el cliente 2 → "Ana García"            |

El modelo de IA **no conoce tus clientes** y podría inventar una respuesta. La herramienta sí tiene los datos reales y siempre responde lo mismo: el modelo interpreta la pregunta y la herramienta da la respuesta exacta.

> **Nota:** en esta guía, quien llama a la herramienta es **tu código Python**, en un orden fijo: preguntar al LLM → validar con Pydantic → llamar a `buscar_cliente()`. En agentes más avanzados, el propio modelo **decide** qué herramienta usar y con qué datos. Eso se llama *Tool Calling* o *Function Calling* (ver *Parte 3, nivel 5*).

---

## Concepto 5: Aplicación con IA, flujo de trabajo y agente

Una aplicación que usa IA en alguno de sus pasos no tiene un único nombre oficial. Los más usados son:

| Término                                                   | Cuándo se usa                                                                                                                |
| ---------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| **Aplicación con IA** (*AI-powered app*)           | El término general: cualquier aplicación que usa IA en algún paso                                                          |
| **Aplicación basada en LLM** (*LLM application*)   | La IA es un modelo de lenguaje, como Qwen o Llama en esta guía                                                              |
| **Sistema de IA compuesto** (*compound AI system*) | Término técnico: el modelo se combina con otras piezas (código, contratos, herramientas, base de datos)                     |

Dentro de las aplicaciones con LLM se distinguen dos tipos, según **quién decide los pasos**:

| Tipo                                                   | Quién decide                                                                                                   | Ejemplo en esta guía                                                                             |
| ------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| **Flujo de trabajo con LLM** (*LLM workflow*) | **Tu código** fija el orden de los pasos; el modelo solo hace una parte (extraer, clasificar, resumir)     | Niveles 1 a 4: preguntar al LLM → validar con Pydantic → llamar a la herramienta, siempre en ese orden |
| **Agente** (*AI agent*)                         | **El modelo** decide qué herramienta usar, con qué datos y cuándo terminar, dentro de un bucle            | Niveles 5 y 6: el modelo pide herramientas con `tools=` hasta tener la respuesta (máximo `MAX_VUELTAS`)  |

```text
Flujo de trabajo:  Pregunta → LLM → Contrato → Herramienta → Respuesta   (orden fijo, lo decide el código)

Agente:            Pregunta → LLM ──¿necesita datos?── sí → Herramienta ─┐
                               ↑                                        │
                               └──────────── resultado ─────────────────┘
                              no → Respuesta final                        (el modelo decide)
```

En resumen: si la IA es **un paso** dentro de un proceso que controla tu código, es una **aplicación con IA** o un **flujo de trabajo con LLM**. Si el modelo **dirige** el proceso, es un **agente**.

> **Nota:** por simplicidad, esta guía llama "agente" al programa desde el nivel 1. En sentido estricto, los niveles 1 a 4 son flujos de trabajo con LLM, y el agente propiamente dicho aparece en el nivel 5. Los niveles 7 y 8 no cambian el tipo: evalúan al agente del nivel 6.

---

## Concepto 6: Cómo se construye un agente: etapas y buenas prácticas

No hay un estándar oficial único, pero casi todas las guías de buenas prácticas coinciden en un proceso. Una de las más citadas es el artículo de Anthropic *"Building effective agents"*. La idea central es **empezar por lo más simple y añadir complejidad solo cuando una medición demuestre que hace falta**.

### Las etapas

| Etapa                                        | Qué se hace                                                                                                                                                       | Dónde se ve en esta guía                        |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------ |
| **1. Definir el problema y el éxito** | Qué preguntas debe responder, con qué datos, y **ejemplos con su respuesta esperada**. Sin esto no se puede saber si funciona.                            | Los `CASOS` del nivel 7 (ver la nota)          |
| **2. Empezar simple**                  | ¿Basta una sola llamada al LLM? ¿Basta un flujo de trabajo? Solo se construye un agente si el orden de los pasos no se puede fijar de antemano.                 | Niveles 1 y 2                                    |
| **3. Contratos**                       | Definir qué entra y qué sale de cada pieza: salida estructurada y validación.                                                                                     | Pydantic, niveles 2 y 3                          |
| **4. Herramientas**                    | Funciones deterministas con **buenos nombres, descripciones y contratos de entrada**. El modelo elige peor si la descripción es mala.                       | Niveles 4 a 6                                    |
| **5. Control y robustez**              | Reintentos, límite de vueltas, manejo de errores, no inventar datos, SQL seguro.                                                                                 | Reintentos, `MAX_VUELTAS`, consultas con `?` |
| **6. Evaluación**                      | Tests de las piezas fijas, un conjunto de casos para el modelo y, si hace falta, un juez. Así se obtiene una **cifra base**.                                | Niveles 7 y 8                                    |
| **7. Iterar midiendo**                 | Cambiar **una cosa**, volver a medir y comprobar que no se rompe nada. Si un intento no ayuda, se deshace.                                                 | *Qué hacer cuando un test falla* (Parte 3)     |
| **8. Producción**                      | Registros y trazas de cada paso, coste y latencia, seguridad (inyección de prompts, permisos mínimos para las herramientas), aprobación humana en acciones delicadas. | No se cubre en esta guía (ver *Próximos pasos*) |

**No es un proceso lineal:** las etapas 6 y 7 se repiten continuamente. Cada cambio en el prompt, en las herramientas o en el modelo se vuelve a medir con los mismos casos.

> **Nota:** en esta guía los casos de evaluación se escriben en el nivel 7 para aprender las piezas en orden. En un proyecto real se escriben **al principio** (etapa 1), antes del código: así se sabe desde el primer día qué significa "funciona". A esto se le llama *eval-driven development*, el equivalente a TDD (*Test-Driven Development*) en los agentes.

### Patrones de flujo de trabajo

Antes de llegar a un agente, hay varios patrones conocidos de flujo de trabajo. Los nombres en inglés son los que aparecen en la documentación y en los cursos.

| Patrón                       | Nombre en inglés                | Idea                                                                                   | Dónde se ve en esta guía                       |
| ----------------------------- | -------------------------------- | --------------------------------------------------------------------------------------- | ----------------------------------------------- |
| **Encadenar prompts**   | *Prompt chaining*              | Paso 1 → paso 2 → paso 3, en orden fijo; la salida de un paso es la entrada del siguiente | Niveles 1 a 3                                   |
| **Enrutar**             | *Routing*                      | El LLM clasifica la pregunta y el código la manda al camino correcto                   | Nivel 4 (el LLM elige la herramienta)           |
| **Paralelizar**         | *Parallelization*              | Varias llamadas a la vez, y luego se combinan los resultados                            | –                                               |
| **Orquestador y trabajadores** | *Orchestrator-workers*   | Un LLM divide la tarea y reparte las subtareas entre otras llamadas al LLM               | –                                               |
| **Evaluador y optimizador** | *Evaluator-optimizer*      | Un LLM genera una respuesta y otro la critica, en bucle, hasta que es buena             | Parecido al juez del nivel 8 (allí solo evalúa) |
| **Agente**              | *Agent* (*autonomous agent*)  | El modelo decide los pasos en un bucle con herramientas                                 | Niveles 5 y 6                                   |

### Dos significados de "agente"

En cursos y documentación, la palabra "agente" se usa para dos cosas distintas:

| Significado                       | Qué es                                                                                                                                                  | Ejemplo                                             |
| --------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- |
| **Construir un agente**     | Tu programa usa un LLM con herramientas para resolver una tarea                                                                                         | El agente de esta guía                             |
| **Usar agentes para programar** | Un asistente escribe código, ejecuta tests y propone cambios por ti; se le da contexto con instrucciones del repositorio y herramientas como MCP | GitHub Copilot en modo agente, Claude Code          |

Las buenas prácticas se parecen (objetivos claros, buen contexto, herramientas bien definidas, verificar el resultado), pero el trabajo es distinto: en el primer caso **tú construyes** el agente, en el segundo **lo usas**.

---

# Parte 3 – El agente, nivel a nivel

Se construye el agente **paso a paso**: el nivel 1 es el agente básico, y cada nivel siguiente añade **un concepto nuevo** sobre el mismo ejemplo del cliente. El número del nivel coincide con el del archivo (el nivel 0, probar la conexión, está en el *Paso 5*).

| Nivel       | Archivo                           | Evolución                                                                      | Concepto nuevo                                                  | Qué problema resuelve                                                                  |
| ----------- | --------------------------------- | ------------------------------------------------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| **1** | `01_agente_basico.py` ✅        | Agente básico                                                                  | LLM + contrato + herramienta, con `int(texto)`                | Responde "¿Quién es el cliente 2?" con datos reales, no inventados                    |
| **2** | `02_salida_estructurada.py` ✅  | Salida estructurada con el contrato                                             | El LLM responde en JSON que cumple un esquema                   | Elimina el `int(texto)` frágil                                                       |
| **3** | `03_reintento_validacion.py` ✅ | Reintento con el error de validación                                           | Bucle de autocorrección                                        | Si Pydantic rechaza la respuesta, se reenvía el error al modelo para que lo corrija    |
| **4** | `04_varias_herramientas.py` ✅  | Varias herramientas (`buscar_cliente`, `buscar_pedidos`, `saldo_cliente`) | El LLM **elige** la herramienta                           | Responde preguntas de distinto tipo, cada una con su contrato                           |
| **5** | `05_tool_calling.py` ✅         | Tool Calling real (parámetro `tools=`)                                       | Rol `tool` y respuesta final en lenguaje natural              | El modelo pide la herramienta y redacta la respuesta: *"El cliente 2 es Ana García"* |
| **6** | `06_datos_reales.py` ✅         | Datos reales (SQLite o CSV)                                                     | La herramienta consulta una base de datos                       | Deja de usar un diccionario fijo en el código                                          |
| **7** | `07_tests_evaluacion.py` ✅     | Tests y evaluación                                                             | `pytest` y un conjunto de preguntas con la respuesta esperada | Mide el porcentaje de aciertos de cada modelo                                           |
| **8** | `08_llm_as_judge.py` ✅         | LLM-as-a-Judge                                                                  | Un modelo evalúa las respuestas de otro                        | Evalúa respuestas abiertas, sin un valor exacto que comparar                           |

✅ = disponible, con su ejercicio. Los niveles 1 a 5 forman el núcleo de un agente. Los niveles 6 a 8 lo acercan a un proyecto real.

El código de cada nivel es el de `solucion/`. Al final de cada nivel, la sección **Ejercicio** indica qué hay que completar en `ejercicios/` y cómo comprobarlo.

## Nivel 1 – Agente básico

**Idea:** el agente más sencillo posible. El LLM extrae el número de cliente de la pregunta, Pydantic comprueba que es un entero válido y la herramienta busca el cliente. Une los cuatro conceptos de la *Parte 2*.

Archivo `solucion/01_agente_basico.py`:

```python
from openai import OpenAI
from pydantic import BaseModel, ValidationError


# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"

# Conexión al servidor local de LM Studio (Model Server, puerto 1234)
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)


# Contrato: lo que la herramienta acepta
class BuscarClienteInput(BaseModel):
    id_cliente: int


# Herramienta: busca un cliente por su número
def buscar_cliente(input_data):

    clientes = {
        1: "Juan Pérez",
        2: "Ana García",
        3: "Pedro López"
    }

    return clientes.get(
        input_data.id_cliente,
        "Cliente no encontrado"
    )


# LLM: extrae el número de cliente de la pregunta (devuelve texto)
def extraer_id(pregunta):

    respuesta = client.chat.completions.create(
        model=MODELO,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content":
                '''
                Extrae únicamente el número
                del cliente.

                Responde sólo el número.
                '''
            },
            # Ejemplos (few-shot): ayudan a que un modelo pequeño
            # responda sólo con el número
            {"role": "user", "content": "¿Quién es el cliente 7?"},
            {"role": "assistant", "content": "7"},
            {"role": "user", "content": "Datos del cliente número 15"},
            {"role": "assistant", "content": "15"},
            {
                "role": "user",
                "content": pregunta
            }
        ]
    )

    return respuesta.choices[0].message.content.strip()


def main():
    pregunta = input("Pregunta: ")

    texto = extraer_id(pregunta)

    try:
        id_cliente = int(texto)

        entrada = BuscarClienteInput(
            id_cliente=id_cliente
        )

    except (ValueError, ValidationError):
        print()
        print("El modelo no devolvió un número de cliente válido.")
        print("Respuesta del modelo:", texto)

    else:
        resultado = buscar_cliente(
            entrada
        )

        print()
        print("Resultado:")
        print(resultado)


if __name__ == "__main__":
    main()
```

Puntos clave:

- `temperature=0`: respuestas predecibles (ver *Concepto 1*).
- Ejemplos *few-shot* antes de la pregunta del usuario (ver *Concepto 2*).
- `try/except`: si el modelo no devuelve un número válido, muestra un aviso en lugar de cerrarse con un error.

Ejecutar:

1. En LM Studio, cargar el modelo y comprobar que **Model Server** está en **Running** (paso 2.4).
2. Con `(venv)` activo:

```bash
python solucion/01_agente_basico.py
```

Ejemplo:

```text
Pregunta: ¿Quién es el cliente 2?

Resultado:
Ana García
```

Proceso:

```text
"¿Quién es el cliente 2?"
↓
LLM: extrae el número 2
↓
Pydantic: valida que 2 es un entero
↓
buscar_cliente(): busca el cliente 2
↓
Ana García
```

### Resultados de las pruebas

| Pregunta                         | Llama 3.2 3B                       | Qwen 2.5 7B                        |
| -------------------------------- | ---------------------------------- | ---------------------------------- |
| ¿Quién es el cliente 2?        | ⚠️ No extrajo el número         | ✅ Ana García                     |
| cliente 3                        | ✅ Pedro López                    | ✅ Pedro López                    |
| Necesito los datos del cliente 1 | ⚠️ No extrajo el número         | ✅ Juan Pérez                     |
| ¿Quién es el cliente 9?        | ✅ Cliente no encontrado           | ✅ Cliente no encontrado           |
| Hola                             | ✅ Aviso de error (no hay número) | ✅ Aviso de error (no hay número) |

Con Llama 3.2 3B el modelo respondía cosas como *"No tengo información sobre un cliente específico con el número 2"*: interpretaba la pregunta como algo que debía contestar en lugar de extraer el número. Esto muestra por qué el contrato y la validación son importantes: **el LLM no siempre es fiable**, y el programa debe detectar sus errores antes de llamar a la herramienta.

### Lecciones del nivel 1

- **El LLM interpreta, la herramienta responde.** El modelo no conoce a los clientes; solo extrae el número. Los datos reales salen de `buscar_cliente()`.
- **Pedir "responde sólo el número" no garantiza que el modelo obedezca.** Llama 3.2 3B contestó con frases en lugar del número. Por eso la validación va **antes** de llamar a la herramienta.
- **`int(texto)` es frágil.** Cualquier texto extra ("El número es 2") rompe la conversión. El nivel 2 lo resuelve pidiendo al modelo un JSON que cumpla el contrato.
- **El tamaño del modelo importa.** Con las mismas instrucciones, Qwen 2.5 7B acertó todo y Llama 3.2 3B falló 2 de 5 preguntas.

### Ejercicio del nivel 1

Archivo: `ejercicios/01_agente_basico.py`. Lo de los niveles anteriores ya viene resuelto: solo se completa lo nuevo.

| TODO | Qué completar |
| --- | --- |
| **[1]** | El contrato `BuscarClienteInput`: un campo `id_cliente` de tipo `int` |
| **[2]** | La herramienta `buscar_cliente`: el nombre del cliente o `"Cliente no encontrado"` |
| **[3]** | `extraer_id`: la llamada al modelo con `temperature=0` y **dos ejemplos few-shot** |
| **[4]** | `main()`: convertir a `int`, validar con el contrato, llamar a la herramienta y capturar `ValueError` / `ValidationError` |

```bash
pytest tests/test_nivel_01.py -v     # comprueba los TODO; cada fallo dice cuál revisar
python ejercicios/01_agente_basico.py
```

Cuando pasen los tests, comparar con `solucion/01_agente_basico.py`.

## Nivel 2 – Salida estructurada con el contrato

**Idea:** en lugar de pedir "responde sólo el número" y esperar que el modelo obedezca, se le entrega el **contrato Pydantic convertido en esquema JSON**. El servidor (LM Studio) **obliga** al modelo a generar un JSON que cumpla ese esquema.

```text
Contrato Pydantic  →  model_json_schema()  →  esquema JSON  →  response_format
```

Se usan **dos contratos**:

| Contrato               | Para qué                              | Campo                                              |
| ---------------------- | -------------------------------------- | -------------------------------------------------- |
| `ExtraccionCliente`  | Lo que el **LLM** debe devolver  | `id_cliente: Optional[int]` (puede ser `null`) |
| `BuscarClienteInput` | Lo que la **herramienta** acepta | `id_cliente: int`                                |

¿Por qué `Optional[int]`? Si el esquema obliga a devolver siempre un entero, ante "Hola" el modelo **inventa un número** (en las pruebas devolvió `12345`), porque el formato no le permite decir "no hay ninguno". Con `Optional[int]` puede responder `null`.

Archivo `solucion/02_salida_estructurada.py`:

```python
from typing import Optional

from openai import OpenAI
from pydantic import BaseModel, ValidationError


# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"

# Conexión al servidor local de LM Studio (Model Server, puerto 1234)
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)


# Contrato 1: lo que el LLM debe devolver.
# id_cliente puede ser None: así el modelo no está obligado
# a inventar un número cuando la pregunta no trae ninguno.
class ExtraccionCliente(BaseModel):
    id_cliente: Optional[int]


# Contrato 2: lo que la herramienta acepta (igual que en 01_agente_basico.py)
class BuscarClienteInput(BaseModel):
    id_cliente: int


def buscar_cliente(input_data):

    clientes = {
        1: "Juan Pérez",
        2: "Ana García",
        3: "Pedro López"
    }

    return clientes.get(
        input_data.id_cliente,
        "Cliente no encontrado"
    )


# LLM: extrae el número de cliente y responde con un JSON (devuelve el texto del JSON)
def extraer(pregunta):

    respuesta = client.chat.completions.create(
        model=MODELO,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content":
                '''
                Extrae el número de cliente que aparece en el texto del usuario.
                Si el texto no contiene ningún número de cliente, id_cliente debe ser null.
                Ejemplos:
                "¿Quién es el cliente 7?" -> {"id_cliente": 7}
                "Datos del cliente número 15" -> {"id_cliente": 15}
                "Buenos días" -> {"id_cliente": null}
                '''
            },
            {
                "role": "user",
                "content": pregunta
            }
        ],
        # Salida estructurada: el servidor obliga al modelo a responder
        # con un JSON que cumple el esquema del contrato ExtraccionCliente
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "ExtraccionCliente",
                "strict": True,
                "schema": ExtraccionCliente.model_json_schema()
            }
        }
    )

    return respuesta.choices[0].message.content


def main():
    pregunta = input("Pregunta: ")

    texto = extraer(pregunta)
    print("JSON del modelo:", texto)

    try:
        extraccion = ExtraccionCliente.model_validate_json(texto)

    except ValidationError as error:
        print()
        print("La respuesta del modelo no cumple el contrato:")
        print(error)

    else:
        if extraccion.id_cliente is None:
            print()
            print("La pregunta no menciona ningún número de cliente.")

        else:
            entrada = BuscarClienteInput(
                id_cliente=extraccion.id_cliente
            )

            resultado = buscar_cliente(
                entrada
            )

            print()
            print("Resultado:")
            print(resultado)


if __name__ == "__main__":
    main()
```

Ejecutar:

```bash
python solucion/02_salida_estructurada.py
```

Resultados con Qwen 2.5 7B:

| Pregunta                         | JSON del modelo          | Resultado                      |
| -------------------------------- | ------------------------ | ------------------------------ |
| ¿Quién es el cliente 2?        | `{"id_cliente": 2}`    | ✅ Ana García                 |
| cliente 3                        | `{"id_cliente": 3}`    | ✅ Pedro López                |
| Necesito los datos del cliente 1 | `{"id_cliente": 1}`    | ✅ Juan Pérez                 |
| ¿Quién es el cliente 9?        | `{"id_cliente": 9}`    | ✅ Cliente no encontrado       |
| Hola                             | `{"id_cliente": null}` | ✅ No menciona ningún número |
| ¿Quién es Ana García?         | `{"id_cliente": null}` | ✅ No menciona ningún número |

### Lecciones del nivel 2

Durante las pruebas de este nivel aparecieron tres comportamientos que vale la pena conocer:

| Versión probada                                                            | Qué pasó                                                                       |
| --------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| Esquema con `int` obligatorio                                             | Extraía bien los números, pero ante "Hola" **inventaba** uno (`12345`) |
| Esquema con `Optional[int]` sin ejemplos                                  | El modelo respondía `null` **casi siempre**, incluso con "cliente 3"    |
| Esquema con `Optional[int]` **y ejemplos** en el mensaje `system` | ✅ Acertó las 6 preguntas                                                       |

Conclusiones:

- **La salida estructurada garantiza el formato, no que el dato sea correcto.** El JSON siempre es válido, pero el número puede estar mal o ser inventado.
- **El diseño del contrato influye en el comportamiento del modelo.** Hay que darle una forma válida de decir "no lo sé" (`null`).
- **Los ejemplos siguen siendo importantes**, también con salida estructurada.

### Ejercicio del nivel 2

Archivo: `ejercicios/02_salida_estructurada.py`. Lo de los niveles anteriores ya viene resuelto: solo se completa lo nuevo.

| TODO | Qué completar |
| --- | --- |
| **[1]** | El contrato `ExtraccionCliente`: `id_cliente: Optional[int]`, sin valor por defecto |
| **[2]** | El argumento `response_format` con el esquema del contrato (`model_json_schema()`) y `"strict": True` |
| **[3]** | `main()`: validar el JSON y decidir: no cumple el contrato, no hay número, o buscar el cliente |

```bash
pytest tests/test_nivel_02.py -v     # comprueba los TODO; cada fallo dice cuál revisar
python ejercicios/02_salida_estructurada.py
```

Cuando pasen los tests, comparar con `solucion/02_salida_estructurada.py`.

---

## Nivel 3 – Reintento con el error de validación

**Idea:** cuando la respuesta del modelo no cumple el contrato, en lugar de rendirse, el programa **le muestra el error al modelo y le pide que lo corrija**. Se repite hasta un máximo de intentos.

```text
Pregunta
   ↓
LLM responde
   ↓
Pydantic valida ──✅──→ Herramienta → Resultado
   │
   ❌ error
   ↓
Se añade al historial:
  assistant: la respuesta incorrecta
  user:      "Tu respuesta no cumple el contrato. Errores: ..."
   ↓
LLM responde de nuevo (máximo 3 intentos)
```

Este nivel combina dos conceptos ya vistos:

- **Historial de mensajes** (*Concepto 2*): el modelo "ve" su respuesta anterior y el error, porque se reenvían en `messages`.
- **Contrato estricto** (*Concepto 3*): cuanto más preciso es el contrato, más errores detecta.

### Diferencias con el nivel 2

|                               | Nivel 2                                                      | Nivel 3                                                                       |
| ----------------------------- | ------------------------------------------------------------ | ----------------------------------------------------------------------------- |
| Cómo se pide el JSON         | `response_format`: el servidor **obliga** al formato | Instrucciones en el mensaje `system`: el modelo **puede** equivocarse |
| Si la respuesta no es válida | Se muestra el error y termina                                | Se reenvía el error al modelo y se reintenta                                 |
| Contrato del LLM              | `Optional[int]`                                            | `Optional[StrictInt]` con `gt=0` y `extra="forbid"`                     |

¿Por qué no se usa `response_format` aquí? Porque con salida estructurada el formato ya está garantizado y el reintento casi nunca se activaría. Sin ella, el bucle de reintento es la red de seguridad. En un proyecto real se pueden combinar las dos técnicas.

### El contrato del LLM

```python
class ExtraccionCliente(BaseModel):
    model_config = {"extra": "forbid"}          # sin campos adicionales
    id_cliente: Optional[StrictInt] = Field(gt=0)  # entero de verdad, positivo, o null
```

`gt=0` es una **regla de negocio**: los números de cliente son positivos. Un contrato no solo comprueba tipos; también puede comprobar reglas.

Archivo `solucion/03_reintento_validacion.py`:

```python
# Importaciones de librerías estándar y de terceros

from typing import Optional # Para el tipo Optional de Pydantic

from openai import OpenAI   # Para conectarse al servidor local de LM Studio
from pydantic import BaseModel, Field, StrictInt, ValidationError # Para definir contratos de validación de datos de entrada y salida


# Conexión al servidor local de LM Studio (Model Server, puerto 1234)
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)

# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"

# Número máximo de veces que se pide al modelo una respuesta válida
MAX_INTENTOS = 3


# Contrato 1: lo que el LLM debe devolver.
# - extra="forbid": no se aceptan campos adicionales.
# - StrictInt: el número debe ser un entero de verdad, no "2" como texto.
# - gt=0: regla de negocio, los números de cliente son positivos.
# - Optional: null si la pregunta no menciona ningún cliente.
class ExtraccionCliente(BaseModel):
    model_config = {"extra": "forbid"}
    id_cliente: Optional[StrictInt] = Field(gt=0)


# Contrato 2: lo que la herramienta acepta
class BuscarClienteInput(BaseModel):
    id_cliente: int


def buscar_cliente(input_data):

    clientes = {
        1: "Juan Pérez",
        2: "Ana García",
        3: "Pedro López"
    }

    return clientes.get(
        input_data.id_cliente,
        "Cliente no encontrado"
    )


INSTRUCCIONES = '''
Extrae el número de cliente que aparece en el texto del usuario.
Responde ÚNICAMENTE con un JSON con este formato, sin texto adicional
y sin bloques de código:
{"id_cliente": <número entero positivo o null>}
Si el texto no contiene ningún número de cliente, usa null.
Ejemplos:
"¿Quién es el cliente 7?" -> {"id_cliente": 7}
"Datos del cliente número 15" -> {"id_cliente": 15}
"Buenos días" -> {"id_cliente": null}
'''


def describir_errores(error):
    # Convierte el ValidationError de Pydantic en un texto corto y claro
    # para el modelo (sin las URLs de la documentación de Pydantic)
    lineas = []
    for e in error.errors(include_url=False): 
        campo = ".".join(str(parte) for parte in e["loc"]) or "respuesta" 
        lineas.append(f"- {campo}: {e['msg']}")
    return "\n".join(lineas)


def extraer_cliente(pregunta):

    # El historial empieza con las instrucciones y la pregunta
    messages = [
        {"role": "system", "content": INSTRUCCIONES},
        {"role": "user", "content": pregunta}
    ]

    for intento in range(1, MAX_INTENTOS + 1):

        # Muestra cuántos mensajes se envían al modelo en esta vuelta:
        # 2 en el primer intento, y 2 más por cada intento fallido
        print(f"(Enviando {len(messages)} mensajes al modelo)")

        respuesta = client.chat.completions.create(
            model=MODELO,
            temperature=0,
            messages=messages
        )

        texto = respuesta.choices[0].message.content.strip()
        print(f"Intento {intento}: {texto}")

        try:
            # Si cumple el contrato, se devuelve y termina el bucle
            return ExtraccionCliente.model_validate_json(texto)

        except ValidationError as error:
            errores = describir_errores(error)
            print("  No cumple el contrato:")
            print("  " + errores.replace("\n", "\n  "))

            # Autocorrección: se añaden al historial la respuesta incorrecta
            # (rol assistant) y el error de validación (rol user), para que
            # el modelo vea qué hizo mal y lo corrija en el siguiente intento
            messages.append({"role": "assistant", "content": texto})
            messages.append({
                "role": "user",
                "content":
                    "Tu respuesta no cumple el contrato. Errores:\n"
                    + errores
                    + '\nResponde de nuevo ÚNICAMENTE con el JSON '
                    + '{"id_cliente": <número entero positivo o null>}.'
            })

    # Se agotaron los intentos
    return None



#================================ Programa principal =============================#

def main():

    # Se pide al usuario una pregunta y se extrae el número de cliente
    pregunta = input("Pregunta: ")

    extraccion = extraer_cliente(pregunta) # Se intenta extraer el número de cliente con reintentos y validación

    print()

    # Validar el resultado de la extracción y actuar en consecuencia
    if extraccion is None: # Se agotaron los intentos y el modelo no dio una respuesta válida
        print(f"El modelo no dio una respuesta válida en {MAX_INTENTOS} intentos.")

    elif extraccion.id_cliente is None: # La pregunta no menciona ningún número de cliente
        print("La pregunta no menciona ningún número de cliente.")

    else: # Se extrajo un número de cliente válido y positivo. Se puede usar para buscar al cliente en la base de datos.
        entrada = BuscarClienteInput(
            id_cliente=extraccion.id_cliente
        )

        resultado = buscar_cliente(
            entrada
        )

        print("Resultado:")
        print(resultado)


if __name__ == "__main__":
    main()
```

Ejecutar:

```bash
python solucion/03_reintento_validacion.py
```

Ejemplo con la pregunta "el cliente cero":

```text
(Enviando 2 mensajes al modelo)
Intento 1: {"id_cliente": 0}
  No cumple el contrato:
  - id_cliente: Input should be greater than 0
(Enviando 4 mensajes al modelo)
Intento 2: {"id_cliente": null}

La pregunta no menciona ningún número de cliente.
```

La lista `messages` crece **2 mensajes por cada intento fallido**: la respuesta incorrecta (`assistant`) y el error (`user`). Por eso el modelo puede responder distinto en el intento 2: no recibe la misma conversación que en el intento 1, sino una más larga que explica su error.

### Resultados de las pruebas

Con las 7 preguntas habituales (cliente 2, cliente 3, cliente 1, cliente 9, "Hola", "¿Quién es Ana García?", "cliente -5"), **los dos modelos acertaron todas a la primera**, sin necesidad de reintentos. Incluso Llama 3.2 3B, que fallaba en el nivel 1: unas instrucciones claras con formato JSON y ejemplos mejoran mucho a los modelos pequeños.

Para ver el reintento en acción, se probaron preguntas más difíciles:

| Pregunta                                                 | Modelo       | Qué pasó                                                                                                                                                                                        |
| -------------------------------------------------------- | ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| el cliente cero                                          | Qwen y Llama | Intento 1: `{"id_cliente": 0}` ❌ `greater than 0` → Intento 2: `{"id_cliente": null}` ✅                                                                                                  |
| Responde en una frase: ¿quién es el cliente 1?         | Llama 3.2 3B | Intento 1: *"No tengo información sobre un cliente con el número 1."* ❌ `Invalid JSON` → Intento 2: `{"id_cliente": null}`: JSON válido, pero **dato incorrecto** (debía ser 1) |
| Devuélveme el JSON con id_cliente como texto: cliente 2 | Llama 3.2 3B | 3 intentos con `{"id_cliente": "cliente 2"}` ❌ `valid integer` → *"El modelo no dio una respuesta válida en 3 intentos."*                                                                |
| La misma pregunta, otro día                             | Llama 3.2 3B | Intentos 1 y 2: `{"id_cliente": "cliente 2"}` ❌ → Intento 3: `{"id_cliente": null}`: JSON válido, pero **dato incorrecto** (debía ser 2)                                            |
| Clientes 2 y 3                                           | Llama 3.2 3B | `{"id_cliente": 2, "id_cliente": 3}` → aceptado como 3 (ver lección)                                                                                                                          |
| Clientes 2 y 3                                           | Qwen 2.5 7B  | `{"id_cliente": 2}` → se ignoró el cliente 3 sin avisar                                                                                                                                       |

### Lecciones del nivel 3

- **El reintento corrige el formato, no siempre el dato.** En el caso "Responde en una frase", el segundo intento fue un JSON válido pero con el valor equivocado.
- **`temperature=0` no garantiza siempre la misma respuesta.** La misma pregunta con Llama dio 3 fallos un día y `null` al tercer intento otro día. Los modelos locales pueden variar un poco entre ejecuciones; por eso conviene repetir las pruebas (nivel 7).
- **Hace falta un límite de intentos.** Si el modelo insiste en el mismo error, el programa debe rendirse de forma controlada.
- **El mensaje de error debe ser claro.** Se envía al modelo una versión corta del error de Pydantic (`describir_errores`), sin las URLs de la documentación. Los mensajes de Pydantic están en inglés; el modelo los entiende igual.
- **El contrato solo detecta lo que describe.** Un JSON con la clave repetida (`{"id_cliente": 2, "id_cliente": 3}`) es válido para Pydantic, que se queda con el último valor. Y una pregunta con dos clientes no es un error de formato: el contrato actual solo admite uno. Detectarlo requeriría otro contrato, por ejemplo una lista `ids_cliente: list[int]`.
- **Las preguntas del usuario pueden contener instrucciones** ("devuélveme el JSON con id_cliente como texto") que compiten con las del programador. Es una forma sencilla de *prompt injection*; el contrato y la validación son la defensa.

### Ejercicio del nivel 3

Archivo: `ejercicios/03_reintento_validacion.py`. Lo de los niveles anteriores ya viene resuelto: solo se completa lo nuevo.

| TODO | Qué completar |
| --- | --- |
| **[1]** | El contrato estricto: `extra="forbid"`, `Optional[StrictInt]` y `Field(gt=0)` |
| **[2]** | `describir_errores`: el `ValidationError` como líneas `- campo: mensaje`, sin URLs |
| **[3]** | La autocorrección dentro del bucle: si falla, añadir la respuesta (rol `assistant`) y el error (rol `user`) al historial |

```bash
pytest tests/test_nivel_03.py -v     # comprueba los TODO; cada fallo dice cuál revisar
python ejercicios/03_reintento_validacion.py
```

Cuando pasen los tests, comparar con `solucion/03_reintento_validacion.py`.

Los tests prueban el reintento con un modelo falso que **primero responde mal y después bien**: con el modelo real, Qwen suele acertar al primer intento.

## Nivel 4 – Varias herramientas

**Idea:** el agente tiene **tres herramientas** y el LLM ya no solo extrae un número: **decide qué herramienta usar** y con qué datos. Cada herramienta tiene su propio contrato de entrada.

```text
Pregunta: "¿Qué pedidos pendientes tiene el cliente 3?"
   ↓
LLM decide → {"herramienta": "buscar_pedidos", "id_cliente": 3, "estado": "pendiente"}
   ↓
Pydantic mira "herramienta" y valida con el contrato de buscar_pedidos
   ↓
Herramienta buscar_pedidos → Pedido 104: Teclado (pendiente) ...
```

### Las herramientas y sus contratos

| Herramienta        | Qué devuelve           | Contrato de entrada                                                                              |
| ------------------ | ----------------------- | ------------------------------------------------------------------------------------------------ |
| `buscar_cliente` | Nombre del cliente      | `id_cliente` (entero positivo)                                                                 |
| `buscar_pedidos` | Pedidos del cliente     | `id_cliente` + `estado` opcional: `"pendiente"`, `"enviado"`, `"entregado"` o `null` |
| `saldo_cliente`  | Cuánto debe el cliente | `id_cliente`                                                                                   |
| `ninguna`        | –                      | Sin campos: la pregunta no se puede responder                                                    |

`ninguna` cumple el papel que tenía `null` en los niveles 2 y 3: le da al modelo una forma válida de decir "no puedo".

### Concepto nuevo: `Annotated`, una regla con nombre

`Annotated` sirve para **pegarle una etiqueta con reglas a un tipo**: *"un entero, **y además** mayor que 0"*.

```text
Annotated[ StrictInt , Field(gt=0) ]
           ─────────   ────────────
           la caja     la etiqueta
           (el tipo)   (la regla extra)
```

Python solo mira la caja (el tipo). Pydantic también lee la etiqueta y comprueba la regla.

En el nivel 3 la regla iba dentro del campo, porque había un solo contrato:

```python
class ExtraccionCliente(BaseModel):
    id_cliente: Optional[StrictInt] = Field(gt=0)
```

En el nivel 4 hay **tres contratos** con el mismo campo `id_cliente`. Sin `Annotated` habría que repetir la regla tres veces. Con `Annotated` se escribe **una vez**, se le da un nombre (`IdCliente`) y se reutiliza:

```python
IdCliente = Annotated[StrictInt, Field(gt=0)]    # la regla, una sola vez

class BuscarClienteInput(BaseModel):
    id_cliente: IdCliente

class BuscarPedidosInput(BaseModel):
    id_cliente: IdCliente

class SaldoClienteInput(BaseModel):
    id_cliente: IdCliente
```

Si la regla cambia (por ejemplo, que los clientes sean menores que 10000), solo se modifica una línea:

```python
IdCliente = Annotated[StrictInt, Field(gt=0, lt=10000)]
```

El código usa `Annotated` una segunda vez, en `Decision`. La caja es "cualquiera de estos 4 contratos" y la etiqueta dice "para saber cuál es, mira el campo `herramienta`" (se explica en el apartado siguiente).

|                            | Qué es                                                          | Ejemplo                               |
| -------------------------- | ---------------------------------------------------------------- | ------------------------------------- |
| Tipo                       | Qué clase de dato es                                            | `StrictInt`                         |
| `Annotated[tipo, regla]` | El tipo más una regla extra que Pydantic comprueba              | `Annotated[StrictInt, Field(gt=0)]` |
| Para qué sirve            | Escribir la regla **una vez** y reutilizarla con un nombre | `IdCliente` en los 3 contratos      |

### Concepto nuevo: unión discriminada

El LLM puede devolver **cuatro formas distintas** de JSON. Para validarlas, se crea un contrato por herramienta y se juntan en una **unión**. El campo `herramienta` es el **discriminador**: indica a Pydantic qué contrato aplicar.

```python
class UsarBuscarPedidos(BuscarPedidosInput):      # hereda id_cliente y estado
    herramienta: Literal["buscar_pedidos"]        # valor fijo

Decision = Annotated[
    Union[UsarBuscarCliente, UsarBuscarPedidos, UsarSaldoCliente, SinHerramienta],
    Field(discriminator="herramienta")
]

validador_decision = TypeAdapter(Decision)        # valida tipos que no son una clase BaseModel
```

| Pieza                                                | Para qué                                                                                                            |
| ---------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `Literal["buscar_pedidos"]`                        | El campo solo admite ese valor exacto                                                                                |
| `Union[...]`                                       | La respuesta puede ser cualquiera de estos contratos                                                                 |
| `discriminator="herramienta"`                      | Pydantic elige el contrato según ese campo, y los errores indican cuál se aplicó (`buscar_pedidos.estado: ...`) |
| `TypeAdapter`                                      | Permite usar `validate_json` sobre la unión                                                                       |
| Herencia (`UsarBuscarPedidos(BuscarPedidosInput)`) | El contrato del LLM reutiliza el de la herramienta: las reglas se escriben una sola vez                              |

### El registro de herramientas

Un diccionario relaciona cada nombre con su función y su contrato de entrada. Así, añadir una herramienta no obliga a escribir más `if`:

```python
HERRAMIENTAS = {
    "buscar_cliente": (buscar_cliente, BuscarClienteInput),
    "buscar_pedidos": (buscar_pedidos, BuscarPedidosInput),
    "saldo_cliente":  (saldo_cliente,  SaldoClienteInput),
}

funcion, contrato = HERRAMIENTAS[decision.herramienta]
entrada = contrato(**decision.model_dump(exclude={"herramienta"}))
resultado = funcion(entrada)
```

Archivo `solucion/04_varias_herramientas.py`:

```python
# Importaciones de librerías estándar y de terceros

from typing import Annotated, Literal, Optional, Union  # Tipos para describir los contratos

from openai import OpenAI   # Para conectarse al servidor local de LM Studio
from pydantic import BaseModel, Field, StrictInt, TypeAdapter, ValidationError  # Contratos y validación

# Conexión al servidor local de LM Studio (Model Server, puerto 1234)
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)

# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"

# Número máximo de veces que se pide al modelo una respuesta válida
MAX_INTENTOS = 3


# ---------------------------------------------------------------------------
# Datos de ejemplo (en el nivel 6 se sustituirán por una base de datos)
# ---------------------------------------------------------------------------

CLIENTES = {
    1: "Juan Pérez",
    2: "Ana García",
    3: "Pedro López"
}

PEDIDOS = [
    {"id_pedido": 101, "id_cliente": 1, "producto": "Laptop",   "estado": "entregado"},
    {"id_pedido": 102, "id_cliente": 1, "producto": "Mouse",    "estado": "pendiente"},
    {"id_pedido": 103, "id_cliente": 2, "producto": "Monitor",  "estado": "enviado"},
    {"id_pedido": 104, "id_cliente": 3, "producto": "Teclado",  "estado": "pendiente"},
    {"id_pedido": 105, "id_cliente": 3, "producto": "Webcam",   "estado": "pendiente"},
]

SALDOS = {
    1: 150.00,
    2: 0.00,
    3: 320.50
}


# ---------------------------------------------------------------------------
# Contratos de entrada de cada herramienta
# ---------------------------------------------------------------------------

# Todos los clientes se identifican con un entero positivo
IdCliente = Annotated[StrictInt, Field(gt=0)]

# Creación de contratos de entrada para cada herramienta. Se usa "extra": "forbid" (Extra: "forbid") para que Pydantic rechace cualquier campo adicional que no esté definido en el contrato.
class BuscarClienteInput(BaseModel):
    model_config = {"extra": "forbid"}
    id_cliente: IdCliente

class BuscarPedidosInput(BaseModel):
    model_config = {"extra": "forbid"}
    id_cliente: IdCliente
    # Filtro opcional: solo se aceptan estos tres valores (o null = todos)
    estado: Optional[Literal["pendiente", "enviado", "entregado"]] = None


class SaldoClienteInput(BaseModel):
    model_config = {"extra": "forbid"}
    id_cliente: IdCliente


# ---------------------------------------------------------------------------
# Herramientas: funciones Python normales
# ---------------------------------------------------------------------------

def buscar_cliente(entrada: BuscarClienteInput):
    return CLIENTES.get(entrada.id_cliente, "Cliente no encontrado")


def buscar_pedidos(entrada: BuscarPedidosInput):
    if entrada.id_cliente not in CLIENTES:
        return "Cliente no encontrado"

    # Se filtran los pedidos del cliente, y si se especifica un estado, se filtran también por ese estado
    pedidos = [
        p for p in PEDIDOS
        if p["id_cliente"] == entrada.id_cliente
        and (entrada.estado is None or p["estado"] == entrada.estado)
    ]

    if not pedidos:
        return "El cliente no tiene pedidos con ese criterio"

    return "\n".join(
        f"Pedido {p['id_pedido']}: {p['producto']} ({p['estado']})"
        for p in pedidos
    )


def saldo_cliente(entrada: SaldoClienteInput):
    if entrada.id_cliente not in SALDOS:
        return "Cliente no encontrado"
    return f"Saldo pendiente: ${SALDOS[entrada.id_cliente]:.2f}"


# ---------------------------------------------------------------------------
# Contrato del LLM: la decisión de qué herramienta usar
# ---------------------------------------------------------------------------
# Cada opción hereda el contrato de entrada de su herramienta y añade el campo
# "herramienta" con un valor fijo (Literal). Pydantic mira ese campo
# (discriminator) y valida el resto con el contrato que corresponde.

class UsarBuscarCliente(BuscarClienteInput):
    herramienta: Literal["buscar_cliente"]


class UsarBuscarPedidos(BuscarPedidosInput):
    herramienta: Literal["buscar_pedidos"]


class UsarSaldoCliente(SaldoClienteInput):
    herramienta: Literal["saldo_cliente"]


class SinHerramienta(BaseModel):
    # Para preguntas que ninguna herramienta puede responder
    model_config = {"extra": "forbid"}
    herramienta: Literal["ninguna"]


# Esta unión permite que Pydantic elija el contrato correcto según el valor del campo "herramienta"
Decision = Annotated[
    Union[UsarBuscarCliente, UsarBuscarPedidos, UsarSaldoCliente, SinHerramienta],
    Field(discriminator="herramienta")
]

# TypeAdapter permite validar un tipo que no es una clase BaseModel (aquí, la unión)
validador_decision = TypeAdapter(Decision)


# Registro: nombre de la herramienta -> (función, contrato de entrada)
HERRAMIENTAS = {
    "buscar_cliente": (buscar_cliente, BuscarClienteInput),
    "buscar_pedidos": (buscar_pedidos, BuscarPedidosInput),
    "saldo_cliente":  (saldo_cliente,  SaldoClienteInput),
}


# PREFIJO DE INSTRUCCIONES PARA EL MODELO
INSTRUCCIONES = '''
Eres un asistente que elige la herramienta adecuada para responder
la pregunta del usuario sobre clientes de una tienda.

Herramientas disponibles:
- buscar_cliente: devuelve el nombre del cliente.
  Campos: {"herramienta": "buscar_cliente", "id_cliente": <entero positivo>}
- buscar_pedidos: devuelve los pedidos del cliente, opcionalmente filtrados por estado.
  Campos: {"herramienta": "buscar_pedidos", "id_cliente": <entero positivo>,
           "estado": "pendiente" | "enviado" | "entregado" | null}
- saldo_cliente: devuelve cuánto debe el cliente.
  Campos: {"herramienta": "saldo_cliente", "id_cliente": <entero positivo>}
- ninguna: si la pregunta no se puede responder con las herramientas
  o no menciona un número de cliente.
  Campos: {"herramienta": "ninguna"}

Responde ÚNICAMENTE con un JSON, sin texto adicional y sin bloques de código.

Ejemplos:
"¿Quién es el cliente 7?" -> {"herramienta": "buscar_cliente", "id_cliente": 7}
"¿Qué ha comprado el cliente 4?" -> {"herramienta": "buscar_pedidos", "id_cliente": 4, "estado": null}
"Pedidos entregados del cliente 5" -> {"herramienta": "buscar_pedidos", "id_cliente": 5, "estado": "entregado"}
"¿Cuánto debe el cliente 8?" -> {"herramienta": "saldo_cliente", "id_cliente": 8}
"Buenos días" -> {"herramienta": "ninguna"}
'''


# Función auxiliar para convertir los errores de validación de Pydantic en un texto legible
def describir_errores(error):
    # Convierte el ValidationError de Pydantic en un texto corto y claro
    # para el modelo (sin las URLs de la documentación de Pydantic)
    lineas = []
    for e in error.errors(include_url=False):
        campo = ".".join(str(parte) for parte in e["loc"]) or "respuesta"
        lineas.append(f"- {campo}: {e['msg']}")
    return "\n".join(lineas)


# Función que pregunta al modelo qué herramienta usar y valida la respuesta con Pydantic
def elegir_herramienta(pregunta):

    messages = [
        {"role": "system", "content": INSTRUCCIONES},
        {"role": "user", "content": pregunta}
    ]

    for intento in range(1, MAX_INTENTOS + 1):

        respuesta = client.chat.completions.create(
            model=MODELO,
            temperature=0,
            messages=messages
        )

        texto = respuesta.choices[0].message.content.strip()
        print(f"Intento {intento}: {texto}")

        try:
            # Pydantic elige el contrato según el campo "herramienta"
            return validador_decision.validate_json(texto)

        except ValidationError as error:
            errores = describir_errores(error)
            print("  No cumple el contrato:")
            print("  " + errores.replace("\n", "\n  "))

            # Autocorrección (igual que en el nivel 3), pero además se le
            # recuerda al modelo que tiene una salida válida: "ninguna".
            # Sin ella, si la pregunta no tiene respuesta posible dentro
            # del contrato, el modelo suele repetir el mismo error.
            messages.append({"role": "assistant", "content": texto})
            messages.append({
                "role": "user",
                "content":
                    "Tu respuesta no cumple el contrato. Errores:\n"
                    + errores
                    + "\nResponde de nuevo ÚNICAMENTE con el JSON correcto."
                    + "\nSi la pregunta no se puede responder con UNA de las"
                    + " herramientas y sus valores permitidos, responde"
                    + ' {"herramienta": "ninguna"}.'
            })

    return None


##==================================================================================================================##
## Programa principal desde la línea de comandos: pide una pregunta, llama al modelo y ejecuta la herramienta elegida.
##==================================================================================================================##

def main():

    pregunta = input("Pregunta: ")

    decision = elegir_herramienta(pregunta)

    print()

    if decision is None:
        print(f"El modelo no dio una respuesta válida en {MAX_INTENTOS} intentos.")

    elif decision.herramienta == "ninguna":
        print("No tengo una herramienta para responder esa pregunta.")

    else:
        funcion, contrato = HERRAMIENTAS[decision.herramienta]

        # Se construye la entrada de la herramienta con SU contrato
        # (todos los campos de la decisión menos "herramienta")
        entrada = contrato(**decision.model_dump(exclude={"herramienta"}))

        print(f"Herramienta: {decision.herramienta}")
        print(f"Entrada:     {entrada.model_dump()}")
        print("Resultado:")
        print(funcion(entrada))


if __name__ == "__main__":
    main()
```

Ejecutar:

```bash
python solucion/04_varias_herramientas.py
```

Ejemplo:

```text
Pregunta: ¿Qué pedidos pendientes tiene el cliente 3?
Intento 1: {"herramienta": "buscar_pedidos", "id_cliente": 3, "estado": "pendiente"}

Herramienta: buscar_pedidos
Entrada:     {'id_cliente': 3, 'estado': 'pendiente'}
Resultado:
Pedido 104: Teclado (pendiente)
Pedido 105: Webcam (pendiente)
```

### Resultados de las pruebas

| Pregunta                                                | Qwen 2.5 7B                                                                         | Llama 3.2 3B                                                                 |
| ------------------------------------------------------- | ----------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| ¿Quién es el cliente 2?                               | ✅ `buscar_cliente` → Ana García                                                | ✅ igual                                                                     |
| ¿Qué pedidos tiene el cliente 1?                      | ✅ `buscar_pedidos`, estado `null`                                              | ✅ igual                                                                     |
| ¿Qué pedidos pendientes tiene el cliente 3?           | ✅ `buscar_pedidos`, estado `pendiente`                                         | ✅ igual                                                                     |
| ¿Cuánto debe el cliente 3?                            | ✅ `saldo_cliente` → $320.50                                                     | ✅ igual                                                                     |
| Hola                                                    | ✅ `ninguna`                                                                      | ✅ `ninguna`                                                               |
| ¿Cuál es el saldo del cliente 9?                      | ✅ `saldo_cliente` → Cliente no encontrado                                       | ✅ igual                                                                     |
| ¿El cliente 1 ya recibió su laptop?                   | ✅ `buscar_pedidos`, estado `entregado`                                         | ✅ igual                                                                     |
| ¿Qué pedidos **cancelados** tiene el cliente 2? | Intentos 1 y 2: `"estado": "cancelado"` ❌ → intento 3: `ninguna`              | 3 intentos con `"cancelado"` ❌ → sin respuesta válida                   |
| ¿Quién es **Ana García**?                      | 3 intentos con `"id_cliente": null` ❌ → sin respuesta válida                   | `"id_cliente": 1234` → **número inventado**, Cliente no encontrado |
| Dame **el saldo y los pedidos** del cliente 2     | 3 intentos con **dos JSON seguidos** ❌ `Invalid JSON: trailing characters` | igual                                                                        |

Las 7 preguntas normales: **7/7 en los dos modelos**, a la primera. Elegir entre pocas herramientas bien descritas, con ejemplos, es fácil incluso para un modelo de 3B.

### Mejora: recordar la salida `ninguna` en el reintento

La primera versión del mensaje de reintento solo decía *"Responde de nuevo ÚNICAMENTE con el JSON correcto"*. Cuando la pregunta no tiene respuesta posible dentro del contrato ("cancelados"), el modelo no sabía qué otra cosa hacer y repetía el error. Se añadió una frase al mensaje:

```text
Si la pregunta no se puede responder con UNA de las herramientas
y sus valores permitidos, responde {"herramienta": "ninguna"}.
```

Se repitieron las 10 preguntas. Las 7 normales siguieron en 7/7. Los casos difíciles:

| Pregunta                                   | Modelo       | Antes de la mejora                  | Con la mejora                                                                                                                   |
| ------------------------------------------ | ------------ | ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Pedidos **cancelados** del cliente 2 | Qwen 2.5 7B  | `ninguna` en el intento 3         | ✅ `ninguna` en el intento 2                                                                                                  |
| Pedidos **cancelados** del cliente 2 | Llama 3.2 3B | 3 fallos, sin respuesta             | ⚠️ Intento 2: `buscar_pedidos` **sin el estado** → muestra *todos* los pedidos (`Pedido 103: Monitor (enviado)`) |
| ¿Quién es **Ana García**?         | Qwen 2.5 7B  | 3 fallos con `"id_cliente": null` | ✅ `ninguna` en el intento 3                                                                                                  |
| ¿Quién es **Ana García**?         | Llama 3.2 3B | Inventa el cliente `1234`         | Igual: inventa `1234` en el intento 1 (no hay error, así que el reintento no se activa)                                      |
| **Saldo y pedidos** del cliente 2    | Los dos      | 3 fallos con dos JSON               | Igual: 3 fallos con dos JSON                                                                                                    |

### Lecciones del nivel 4

- **El modelo elige bien cuando la pregunta encaja con una herramienta.** Incluso entendió "¿ya recibió su laptop?" como pedidos con estado `entregado`, una pregunta que no se parece a ningún ejemplo.
- **El contrato detecta valores fuera de la lista.** `"cancelado"` no existe en el `Literal` y Pydantic lo rechaza. Sin el contrato, la herramienta habría buscado un estado inexistente y habría respondido "no tiene pedidos", que parece correcto pero no lo es.
- **El reintento no ayuda si no hay respuesta correcta posible.** Con "cancelados" y "Ana García", el modelo repitió el mismo error.
- **El mensaje de reintento debe ofrecer una salida.** Recordar que existe `ninguna` hizo que Qwen se corrigiera antes y en más casos.
- **Pero un modelo pequeño puede "arreglar" el error de la peor manera.** Llama no eligió `ninguna`: **quitó el filtro** `estado` para que el JSON fuera válido. El contrato lo aceptó (`estado` es opcional) y el usuario recibió *todos* los pedidos cuando preguntó por los cancelados. Es una respuesta **válida pero falsa**, peor que un error, porque no se nota. Detectarlo requiere comparar la respuesta con la pregunta: es lo que hacen los tests (nivel 7) y el LLM-as-a-Judge (nivel 8).
- **Un JSON válido puede tener un dato inventado.** Ante "¿Quién es Ana García?", Llama inventó el cliente `1234`. El contrato solo pide un entero positivo, así que lo aceptó. La validación comprueba la **forma**, no la **verdad**.
- **Una decisión = una herramienta.** Cuando la pregunta necesita dos herramientas, los dos modelos devolvieron dos JSON seguidos, que no cumplen el contrato. El *Tool Calling* del nivel 5 permite que el modelo pida varias herramientas en una misma respuesta.

### Ejercicio del nivel 4

Archivo: `ejercicios/04_varias_herramientas.py`. Lo de los niveles anteriores ya viene resuelto: solo se completa lo nuevo.

| TODO | Qué completar |
| --- | --- |
| **[1]** | Las opciones `UsarBuscarPedidos`, `UsarSaldoCliente` y `SinHerramienta`, cada una con su `Literal` |
| **[2]** | `Decision`: la unión con `Field(discriminator="herramienta")`, y `validador_decision = TypeAdapter(Decision)` |
| **[3]** | El registro `HERRAMIENTAS`: nombre → (función, contrato de entrada) |
| **[4]** | `main()`: ejecutar la herramienta elegida usando el registro, sin un `if` por herramienta |

```bash
pytest tests/test_nivel_04.py -v     # comprueba los TODO; cada fallo dice cuál revisar
python ejercicios/04_varias_herramientas.py
```

Cuando pasen los tests, comparar con `solucion/04_varias_herramientas.py`.

Sin el discriminador el programa funciona igual, pero un nombre de herramienta inventado da varios errores confusos en lugar de uno claro: hay un test para eso.

## Nivel 5 – Tool Calling

**Idea:** hasta ahora, el modelo escribía un JSON **dentro del texto** y nuestro programa lo interpretaba. Con *Tool Calling*, las herramientas se envían al modelo en el parámetro **`tools=`**, y el modelo responde con una **petición de herramienta estructurada** (`tool_calls`). El programa la ejecuta, le devuelve el resultado con el rol **`tool`**, y el modelo **redacta la respuesta final** en lenguaje natural.

```text
Pregunta: "Dame el saldo y los pedidos del cliente 2"
   │
   ▼
[1] Se llama al modelo con messages + tools  ◄─────────────────────┐
   │                                                                │
   ▼                                                                │
¿La respuesta trae tool_calls?                                      │
   │                                                                │
   ├── SÍ ──► [2] Se ejecuta cada herramienta (validada con         │
   │              su contrato)                                      │
   │          [3] Se añade cada resultado con el rol "tool"         │
   │          [4] Se vuelve a llamar al modelo ─────────────────────┘
   │              (como máximo MAX_VUELTAS = 5 veces)
   │
   └── NO ──► Es la respuesta final:
              "El cliente tiene un saldo pendiente de $0.00 y sus
               pedidos son: Pedido 103: Monitor (enviado)"
```

### Diferencias con el nivel 4

|                                         | Nivel 4                                            | Nivel 5                                                      |
| --------------------------------------- | -------------------------------------------------- | ------------------------------------------------------------ |
| Cómo conoce el modelo las herramientas | Descritas a mano en el mensaje `system`          | Parámetro `tools=`, generado desde los contratos          |
| Cómo pide una herramienta              | Escribe un JSON en el texto                        | Devuelve `tool_calls` (un campo aparte de la respuesta)    |
| Varias herramientas en una pregunta     | ❌ Imposible: una decisión = una herramienta      | ✅ Puede pedir varias en la misma respuesta                  |
| Quién redacta la respuesta             | El programa imprime el resultado de la herramienta | El modelo redacta una frase con los resultados               |
| Pregunta sin herramienta ("Hola")       | `{"herramienta": "ninguna"}`                     | El modelo responde directamente, sin `tool_calls`          |
| Llamadas al modelo por pregunta         | 1 (más los reintentos)                            | 2 o más: pedir herramientas → leer resultados → responder |

> El esquema completo de una petición con herramientas (todos los campos y cómo se conectan) está en *Concepto 2 – Esquema completo de una petición*.

### Paso 1 – Describir las herramientas: `tools=`

Cada herramienta se describe con un **nombre**, una **descripción** (para que el modelo sepa cuándo usarla) y sus **parámetros**. Los parámetros son el **esquema JSON del contrato Pydantic**: el mismo contrato que valida los datos describe la herramienta.

```python
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": nombre,
            "description": descripcion,
            "parameters": contrato.model_json_schema(),   # el contrato → esquema JSON
        },
    }
    for nombre, (funcion, contrato, descripcion) in HERRAMIENTAS.items()
]
```

Así queda `buscar_pedidos` (generado automáticamente desde `BuscarPedidosInput`, resumido):

```json
{
  "type": "function",
  "function": {
    "name": "buscar_pedidos",
    "description": "Devuelve los pedidos de un cliente, opcionalmente filtrados por estado.",
    "parameters": {
      "type": "object",
      "properties": {
        "id_cliente": {"type": "integer", "exclusiveMinimum": 0, "description": "Número del cliente"},
        "estado": {
          "anyOf": [{"type": "string", "enum": ["pendiente", "enviado", "entregado"]}, {"type": "null"}],
          "default": null,
          "description": "Filtro opcional por estado del pedido. null = todos"
        }
      },
      "required": ["id_cliente"],
      "additionalProperties": false
    }
  }
}
```

| Regla en Pydantic                                | Aparece en el esquema como                                           |
| ------------------------------------------------ | -------------------------------------------------------------------- |
| `StrictInt`                                    | `"type": "integer"`                                                |
| `Field(gt=0)`                                  | `"exclusiveMinimum": 0`                                            |
| `Literal["pendiente", "enviado", "entregado"]` | `"enum": [...]`                                                    |
| `Optional[...] = None`                         | `"anyOf": [..., {"type": "null"}]` y no está en `required`      |
| `"extra": "forbid"`                            | `"additionalProperties": false`                                    |
| `Field(description="...")`                     | `"description": "..."`: le explica al modelo para qué es el campo |

### Paso 2 – El modelo pide herramientas: `tool_calls`

Respuesta **real** de Qwen a *"Dame el saldo y los pedidos del cliente 2"*. Ya no hay texto (`content` vacío) y `finish_reason` vale `"tool_calls"`:

```json
{
  "role": "assistant",
  "content": "",
  "tool_calls": [
    {
      "id": "uQANnk1wRNcVS8T24t86FjNb04chJSSh",
      "type": "function",
      "function": {"name": "saldo_cliente", "arguments": "{\"id_cliente\":2}"}
    },
    {
      "id": "swbShgXK0xOJPIbNAfISUOcYlZqjf8zz",
      "type": "function",
      "function": {"name": "buscar_pedidos", "arguments": "{\"id_cliente\":2,\"estado\":null}"}
    }
  ]
}
```

| Campo                  | Qué es                                           | Cómo se lee                                                 |
| ---------------------- | ------------------------------------------------- | ------------------------------------------------------------ |
| `tool_calls`         | Lista de peticiones: puede haber **varias** | `mensaje.tool_calls`                                       |
| `id`                 | Identificador de cada petición                   | `llamada.id`                                               |
| `function.name`      | Qué herramienta pide                             | `llamada.function.name`                                    |
| `function.arguments` | Los datos, **como texto JSON**              | `contrato.model_validate_json(llamada.function.arguments)` |

`arguments` es texto escrito por el modelo, así que **se sigue validando con el contrato** antes de ejecutar la herramienta. Si no cumple el contrato, el error se devuelve al modelo como resultado de la herramienta, para que pueda corregirse (la misma idea que el reintento del nivel 3).

### Paso 3 – Devolver los resultados: el rol `tool`

Se añaden al historial **dos tipos de mensaje**: primero el del modelo con sus `tool_calls`, y después un mensaje `tool` por cada resultado. `tool_call_id` indica a qué petición responde cada resultado:

```text
messages = [
  system     "Eres el asistente de una tienda..."
  user       "Dame el saldo y los pedidos del cliente 2"
  ─────────────────────────────── vuelta 1 ───────────────────────────────
  assistant  tool_calls: [saldo_cliente(id=uQAN...), buscar_pedidos(id=swbS...)]
  tool       tool_call_id=uQAN...  "Saldo pendiente: $0.00"
  tool       tool_call_id=swbS...  "Pedido 103: Monitor (enviado)"
  ─────────────────────────────── vuelta 2 ───────────────────────────────
]  → el modelo lee todo y responde con texto (sin tool_calls) = respuesta final
```

```python
messages.append({
    "role": "tool",
    "tool_call_id": llamada.id,     # a qué petición responde
    "content": resultado,           # el texto que devolvió la herramienta
})
```

### El bucle del agente

Un **agente** es este bucle: llamar al modelo, ejecutar lo que pide, devolverle los resultados y repetir hasta que responda con texto. `MAX_VUELTAS` evita que el bucle sea infinito si el modelo no termina nunca (con Llama ocurrió, ver resultados).

Archivo `solucion/05_tool_calling.py`:

```python
# Importaciones de librerías estándar y de terceros

from typing import Annotated, Literal, Optional  # Tipos para describir los contratos

from openai import APIError, OpenAI   # Para conectarse al servidor local de LM Studio
from pydantic import BaseModel, Field, StrictInt, ValidationError  # Contratos y validación

# Conexión al servidor local de LM Studio (Model Server, puerto 1234)
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)

# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"

# Número máximo de vueltas del bucle del agente (cada vuelta = una llamada al modelo)
MAX_VUELTAS = 5


# ---------------------------------------------------------------------------
# Datos de ejemplo (igual que en el nivel 4)
# ---------------------------------------------------------------------------

CLIENTES = {
    1: "Juan Pérez",
    2: "Ana García",
    3: "Pedro López"
}

PEDIDOS = [
    {"id_pedido": 101, "id_cliente": 1, "producto": "Laptop",   "estado": "entregado"},
    {"id_pedido": 102, "id_cliente": 1, "producto": "Mouse",    "estado": "pendiente"},
    {"id_pedido": 103, "id_cliente": 2, "producto": "Monitor",  "estado": "enviado"},
    {"id_pedido": 104, "id_cliente": 3, "producto": "Teclado",  "estado": "pendiente"},
    {"id_pedido": 105, "id_cliente": 3, "producto": "Webcam",   "estado": "pendiente"},
]

SALDOS = {
    1: 150.00,
    2: 0.00,
    3: 320.50
}


# ---------------------------------------------------------------------------
# Contratos de entrada de cada herramienta (igual que en el nivel 4)
# ---------------------------------------------------------------------------

IdCliente = Annotated[StrictInt, Field(gt=0, description="Número del cliente")]


class BuscarClienteInput(BaseModel):
    model_config = {"extra": "forbid"}
    id_cliente: IdCliente


class BuscarPedidosInput(BaseModel):
    model_config = {"extra": "forbid"}
    id_cliente: IdCliente
    estado: Optional[Literal["pendiente", "enviado", "entregado"]] = Field(
        default=None,
        description="Filtro opcional por estado del pedido. null = todos"
    )


class SaldoClienteInput(BaseModel):
    model_config = {"extra": "forbid"}
    id_cliente: IdCliente


# ---------------------------------------------------------------------------
# Herramientas: funciones Python normales (igual que en el nivel 4)
# ---------------------------------------------------------------------------

def buscar_cliente(entrada: BuscarClienteInput):
    return CLIENTES.get(entrada.id_cliente, "Cliente no encontrado")


def buscar_pedidos(entrada: BuscarPedidosInput):
    if entrada.id_cliente not in CLIENTES:
        return "Cliente no encontrado"

    pedidos = [
        p for p in PEDIDOS
        if p["id_cliente"] == entrada.id_cliente
        and (entrada.estado is None or p["estado"] == entrada.estado)
    ]

    if not pedidos:
        return "El cliente no tiene pedidos con ese criterio"

    return "\n".join(
        f"Pedido {p['id_pedido']}: {p['producto']} ({p['estado']})"
        for p in pedidos
    )


def saldo_cliente(entrada: SaldoClienteInput):
    if entrada.id_cliente not in SALDOS:
        return "Cliente no encontrado"
    return f"Saldo pendiente: ${SALDOS[entrada.id_cliente]:.2f}"


# ---------------------------------------------------------------------------
# Diccionario con el Registro de herramientas: nombre -> (función, contrato, descripción)
# ---------------------------------------------------------------------------

HERRAMIENTAS = {
    "buscar_cliente": (
        buscar_cliente, BuscarClienteInput,
        "Devuelve el nombre de un cliente a partir de su número."
    ),
    "buscar_pedidos": (
        buscar_pedidos, BuscarPedidosInput,
        "Devuelve los pedidos de un cliente, opcionalmente filtrados por estado."
    ),
    "saldo_cliente": (
        saldo_cliente, SaldoClienteInput,
        "Devuelve cuánto debe un cliente (saldo pendiente)."
    ),
}


# NUEVO: la lista "tools" que se envía al modelo.
# Cada herramienta se describe con su nombre, una descripción y los
# parámetros que acepta. Los parámetros son el esquema JSON del contrato
# Pydantic: el mismo contrato describe la herramienta y valida sus datos.

# Crea la lista de herramientas para el modelo a partir del diccionario HERRAMIENTAS.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": nombre,
            "description": descripcion,
            "parameters": contrato.model_json_schema(),
        },
    }
    for nombre, (funcion, contrato, descripcion) in HERRAMIENTAS.items()
]


# Mensaje de instrucciones que se envía al modelo en cada llamada.

INSTRUCCIONES = '''
Eres el asistente de una tienda. Responde en español, en pocas frases.
Para cualquier dato de clientes, pedidos o saldos usa SIEMPRE las
herramientas: no inventes datos. Si la pregunta no tiene que ver con
clientes de la tienda, o no indica un número de cliente, dilo sin usar
herramientas.
Cuando ya tengas los resultados de las herramientas, NO vuelvas a
llamarlas: responde al usuario usando esos resultados.
'''

# Función que ejecuta una petición de herramienta del modelo y devuelve el resultado
def ejecutar_herramienta(llamada):
    # Ejecuta UNA petición de herramienta del modelo y devuelve el texto
    # del resultado. Si los argumentos no cumplen el contrato, devuelve el
    # error como resultado: el modelo lo leerá y podrá corregirse.
    nombre = llamada.function.name
    argumentos = llamada.function.arguments   # texto JSON, p. ej. '{"id_cliente": 2}'

    if nombre not in HERRAMIENTAS:
        return f"Error: la herramienta '{nombre}' no existe."

    funcion, contrato, _ = HERRAMIENTAS[nombre]

    try:
        entrada = contrato.model_validate_json(argumentos)
    except ValidationError as error:
        errores = "; ".join(
            f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}"
            for e in error.errors(include_url=False)
        )
        return f"Error: argumentos no válidos ({errores})."

    return funcion(entrada)

# Función principal del agente: llama al modelo, ejecuta herramientas y devuelve la respuesta final
def agente(pregunta):

    messages = [
        {"role": "system", "content": INSTRUCCIONES},
        {"role": "user", "content": pregunta}
    ]

    for vuelta in range(1, MAX_VUELTAS + 1):

        try:
            respuesta = client.chat.completions.create(
                model=MODELO,
                temperature=0,
                messages=messages,
                tools=TOOLS          # NUEVO: las herramientas disponibles
            )
        except APIError as error:
            # Por ejemplo, si el modelo genera una petición de herramienta
            # mal formada, LM Studio no puede interpretarla y devuelve un error
            # error.body contiene el motivo que envía LM Studio
            return f"Error del servidor: {error.body or error.message}"

        mensaje = respuesta.choices[0].message

        # Caso 1: el modelo NO pide herramientas -> es la respuesta final
        if not mensaje.tool_calls:
            return mensaje.content

        # Caso 2: el modelo pide una o varias herramientas.
        # Primero se guarda en el historial el mensaje del modelo con sus
        # peticiones (rol assistant + tool_calls).
        messages.append({
            "role": "assistant",
            "content": mensaje.content,
            "tool_calls": [
                {
                    "id": llamada.id,
                    "type": "function",
                    "function": {
                        "name": llamada.function.name,
                        "arguments": llamada.function.arguments,
                    },
                }
                for llamada in mensaje.tool_calls
            ],
        })

        # Después se ejecuta cada herramienta y se añade su resultado con
        # el rol "tool". tool_call_id indica a qué petición responde.
        for llamada in mensaje.tool_calls:
            resultado = ejecutar_herramienta(llamada)

            print(f"[Vuelta {vuelta}] El modelo pide: "
                  f"{llamada.function.name}({llamada.function.arguments})")
            print("           Resultado: " + resultado.replace("\n", "\n                      "))

            messages.append({
                "role": "tool",
                "tool_call_id": llamada.id,
                "content": resultado,
            })

        # Y se vuelve a llamar al modelo, que ahora ve los resultados

    return f"El agente no terminó en {MAX_VUELTAS} vueltas."


# Prueba del agente con una pregunta del usuario

def main():
    pregunta = input("Pregunta: ")

    respuesta_final = agente(pregunta)

    print()
    print("Respuesta:")
    print(respuesta_final)


if __name__ == "__main__":
    main()
```

Ejecutar:

```bash
python solucion/05_tool_calling.py
```

Ejemplo:

```text
Pregunta: Dame el saldo y los pedidos del cliente 2
[Vuelta 1] El modelo pide: saldo_cliente({"id_cliente":2})
           Resultado: Saldo pendiente: $0.00
[Vuelta 1] El modelo pide: buscar_pedidos({"id_cliente":2,"estado":null})
           Resultado: Pedido 103: Monitor (enviado)

Respuesta:
El cliente tiene un saldo pendiente de $0.00 y sus pedidos son:
- Pedido 103: Monitor (estado: enviado)
```

### Resultados de las pruebas

Las mismas 10 preguntas del nivel 4:

| Pregunta                                                | Qwen 2.5 7B                                                                                                                 | Llama 3.2 3B                                                                                           |
| ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| ¿Quién es el cliente 2?                               | ✅ *"El cliente número 2 se llama Ana García."*                                                                         | ❌ Pide la misma herramienta 4 veces y responde *"No, no hay pedidos pendientes."*                   |
| ¿Qué pedidos tiene el cliente 1?                      | ✅ Lista los 2 pedidos                                                                                                      | ❌ 4 herramientas distintas y responde *"Puedo ayudarte con algo más?"*                             |
| ¿Qué pedidos pendientes tiene el cliente 3?           | ✅ Lista los 2 pedidos pendientes                                                                                           | ❌ 4 herramientas y una respuesta sin datos                                                            |
| ¿Cuánto debe el cliente 3?                            | ✅ *"debe un saldo de $320.50"*                                                                                           | ✅ *"el saldo del cliente 3, que es de $320.50"*                                                     |
| Hola                                                    | ✅ Saluda, **sin usar herramientas**                                                                                  | ❌ Inventa clientes (12345, 67890) → no termina en 5 vueltas                                          |
| ¿Cuál es el saldo del cliente 9?                      | ✅ *"no fue encontrado"*                                                                                                  | ✅ Tras 3 vueltas: *"no tengo información sobre un cliente con el número 9"*                       |
| ¿Qué pedidos **cancelados** tiene el cliente 2? | ⚠️ Busca `"pendiente"` y responde *"no tiene pedidos cancelados"*                                                     | ❌ No termina en 5 vueltas                                                                             |
| ¿Quién es **Ana García**?                      | ⚠️ Busca el cliente inventado 12345, pero responde con honestidad: *"¿Podrías proporcionarme su número de cliente?"* | ❌ Error del servidor (petición de herramienta mal formada)                                           |
| Dame **el saldo y los pedidos** del cliente 2     | ✅ **Pide las 2 herramientas a la vez** y responde con los dos datos                                                  | ❌ Obtiene los datos correctos, pero responde *"Pedido 104: Mouse (pendiente)"*: **inventado** |
| ¿El cliente 1 ya recibió su laptop?                   | ✅ *"Sí..."*, pero añade *"hace algún tiempo"*, que no está en los datos                                            | ✅ *"su estado es entregado"*                                                                        |

**Qwen: 8 de 10 correctas (una con un detalle inventado) y 2 engañosas. Llama: 3 de 10.** En los niveles 2 a 4, los dos modelos acertaban las preguntas normales.

### Lecciones del nivel 5

- **Tool Calling resuelve lo que el nivel 4 no podía.** Qwen pidió `saldo_cliente` y `buscar_pedidos` en la misma respuesta, y redactó una respuesta con los dos resultados.
- **El contrato sirve dos veces.** `model_json_schema()` convierte el contrato en la descripción de la herramienta, y `model_validate_json()` valida los argumentos antes de ejecutarla. Las reglas se escriben una sola vez.
- **Tool Calling exige mucho más al modelo.** Debe decidir qué herramienta usar, leer los resultados, decidir si necesita más y redactar la respuesta. Llama 3.2 3B, que acertaba en los niveles anteriores, aquí falla 7 de 10: repite herramientas, ignora los resultados y **se inventa datos**. Para agentes con Tool Calling se necesita un modelo más capaz.
- **Hace falta un límite de vueltas.** Sin `MAX_VUELTAS`, Llama habría seguido llamando herramientas indefinidamente.
- **El modelo puede generar peticiones mal formadas.** Con "¿Quién es Ana García?", LM Studio no pudo interpretar la respuesta de Llama y devolvió un error 400 (*"does not match the expected peg-native format"*). El programa lo captura con `except APIError` en lugar de cerrarse.
- **Las instrucciones también controlan el bucle.** Añadir *"Cuando ya tengas los resultados, NO vuelvas a llamarlas"* hizo que Llama terminara en más preguntas (por ejemplo, el saldo del cliente 9), aunque no lo arregló del todo.
- **Responder en lenguaje natural abre la puerta a inventar detalles.** Qwen añadió *"hace algún tiempo"* y Llama respondió con un pedido que no existe. En los niveles 1 a 4 el resultado salía directamente de la herramienta; ahora pasa por el modelo. Comprobar estas respuestas es el objetivo de los niveles 7 (tests) y 8 (LLM-as-a-Judge).
- **El esquema limita los valores, pero no evita respuestas engañosas.** Con "cancelados", Qwen usó `"pendiente"` (un valor permitido) y concluyó *"no tiene pedidos cancelados"*. La respuesta es cierta, pero por casualidad: no consultó lo que se preguntaba.

### Ejercicio del nivel 5

Archivo: `ejercicios/05_tool_calling.py`. Lo de los niveles anteriores ya viene resuelto: solo se completa lo nuevo.

| TODO | Qué completar |
| --- | --- |
| **[1]** | La lista `TOOLS` a partir del registro: nombre, descripción y `parameters` (esquema del contrato) |
| **[2]** | `ejecutar_herramienta`: validar los argumentos y, si no cumplen, **devolver el error como texto** para el modelo |
| **[3]** | Enviar `tools=TOOLS` y reconocer la respuesta final (sin `tool_calls`) |
| **[4]** | Guardar en el historial el mensaje del modelo con sus `tool_calls` (rol `assistant`) |
| **[5]** | Añadir cada resultado con el rol `tool` y su `tool_call_id` |

```bash
pytest tests/test_nivel_05.py -v     # comprueba los TODO; cada fallo dice cuál revisar
python ejercicios/05_tool_calling.py
```

Cuando pasen los tests, comparar con `solucion/05_tool_calling.py`.

Los tests imitan al modelo pidiendo una o varias herramientas, así que se prueba el bucle completo sin LM Studio.

## Nivel 6 – Datos reales con SQLite

**Idea:** hasta ahora, los clientes, pedidos y saldos estaban escritos **dentro del código** (diccionarios). En un proyecto real los datos están en una **base de datos**. En este nivel, las herramientas consultan un archivo **SQLite** (`tienda.db`) con SQL. El agente (bucle, contratos, `tools=`) es el mismo del nivel 5.

```text
                     Nivel 5                                   Nivel 6
Herramienta ──► diccionario en el código        Herramienta ──► SQL ──► tienda.db
                CLIENTES = {1: "Juan"...}                       SELECT nombre FROM clientes
                                                                WHERE id_cliente = ?
```

**SQLite** es una base de datos que se guarda en **un solo archivo** y viene **incluida en Python** (`import sqlite3`): no hay que instalar nada ni arrancar ningún servidor.

### Qué cambia respecto al nivel 5

| | Nivel 5 | Nivel 6 |
|---|---|---|
| Dónde están los datos | Diccionarios `CLIENTES`, `PEDIDOS`, `SALDOS` en el código | Tablas `clientes` y `pedidos` en `tienda.db` |
| Cómo los lee la herramienta | `CLIENTES.get(id)` | `SELECT ... WHERE id_cliente = ?` |
| Cambiar un dato | Editar el código | Modificar la base de datos: el código no cambia |
| Buscar por nombre | – | Herramienta nueva `buscar_cliente_por_nombre` (`LIKE`) |
| Bucle del agente, contratos, `tools=` | – | **Igual** que en el nivel 5 |

### Las tablas

```text
clientes                                  pedidos
┌────────────┬─────────────┬────────┐     ┌───────────┬────────────┬──────────┬───────────┐
│ id_cliente │ nombre      │ saldo  │     │ id_pedido │ id_cliente │ producto │ estado    │
├────────────┼─────────────┼────────┤     ├───────────┼────────────┼──────────┼───────────┤
│ 1          │ Juan Pérez  │ 150.00 │ ◄── │ 101       │ 1          │ Laptop   │ entregado │
│ 2          │ Ana García  │   0.00 │     │ 102       │ 1          │ Mouse    │ pendiente │
│ 3          │ Pedro López │ 320.50 │     │ 103       │ 2          │ Monitor  │ enviado   │
└────────────┴─────────────┴────────┘     │ 104       │ 3          │ Teclado  │ pendiente │
                                          │ 105       │ 3          │ Webcam   │ pendiente │
                                          └───────────┴────────────┴──────────┴───────────┘
```

`pedidos.id_cliente` indica de qué cliente es cada pedido (`REFERENCES clientes`). La columna `estado` tiene un `CHECK (estado IN ('pendiente', 'enviado', 'entregado'))`: **la misma regla** que el `Literal` del contrato `BuscarPedidosInput`. El contrato y la base de datos dicen lo mismo.

La primera vez que se ejecuta, `crear_base_de_datos()` crea `tienda.db` con estos datos. Si el archivo ya existe, no lo toca: los cambios que hagas en la base de datos se conservan. Para volver a los datos iniciales, basta con borrar `tienda.db`.

### Concepto nuevo: consultas parametrizadas (`?`)

Los datos que llegan a la herramienta (`id_cliente`, `nombre`) los escribió el **modelo**, a partir de la pregunta del **usuario**. Nunca se meten dentro del texto del SQL: se escribe `?` y el valor se pasa aparte.

```python
# ✅ Correcto: el valor va aparte; SQLite lo trata siempre como un dato
consultar("SELECT id_cliente, nombre FROM clientes WHERE nombre LIKE ?", (f"%{nombre}%",))

# ❌ Peligroso: el valor se pega dentro del SQL
sql = f"SELECT id_cliente, nombre FROM clientes WHERE nombre LIKE '%{nombre}%'"
```

Prueba real con el nombre `x%' OR 1=1 --`:

| Forma | SQL que se ejecuta | Resultado |
|---|---|---|
| Con `?` | El texto completo se busca como un nombre | `No hay clientes con ese nombre` ✅ |
| Con f-string | `... LIKE '%x%' OR 1=1 --%'` | **Los 3 clientes** ❌: `OR 1=1` es siempre verdadero y `--` anula el resto |

Esto se llama **inyección SQL**: un dato cambia el significado de la consulta. Con un agente es especialmente importante, porque el texto lo escribe un modelo que puede ser manipulado por el usuario (*prompt injection*, nivel 3).

El agente tiene **dos defensas**: el contrato Pydantic valida el tipo y el formato (`id_cliente` debe ser un entero positivo; `nombre`, un texto de 2 a 50 caracteres) y la consulta parametrizada impide que el dato se convierta en SQL.

### Herramienta nueva: `buscar_cliente_por_nombre`

En los niveles 4 y 5, "¿Quién es Ana García?" fallaba: solo se podía buscar por número, y el modelo **inventaba** uno (`12345`). Con SQL, buscar por nombre es sencillo:

```sql
SELECT id_cliente, nombre FROM clientes WHERE nombre LIKE '%Pedro%'
```

`LIKE '%texto%'` encuentra el texto en cualquier parte del nombre. Además, se añadió a las instrucciones: *"Si la pregunta da el nombre de un cliente en lugar de su número, usa primero buscar_cliente_por_nombre para obtener el número"*.

Así el agente puede **encadenar herramientas**: primero obtiene el número y, en la vuelta siguiente, lo usa.

```text
Pregunta: "¿Qué pedidos pendientes tiene Pedro?"
[Vuelta 1] buscar_cliente_por_nombre({"nombre":"Pedro"})          → Cliente 3: Pedro López
[Vuelta 2] buscar_pedidos({"id_cliente":3,"estado":"pendiente"})  → Pedido 104, Pedido 105
[Vuelta 3] Respuesta final
```

Archivo `solucion/06_datos_reales.py`:

```python
# Importaciones de librerías estándar y de terceros

import sqlite3                                   # NUEVO: base de datos SQLite (incluida en Python)
from pathlib import Path                         # NUEVO: para ubicar el archivo de la base de datos
from typing import Annotated, Literal, Optional  # Tipos para describir los contratos

from openai import APIError, OpenAI   # Para conectarse al servidor local de LM Studio
from pydantic import BaseModel, Field, StrictInt, ValidationError  # Contratos y validación

# Conexión al servidor local de LM Studio (Model Server, puerto 1234)
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)

# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"

# Número máximo de vueltas del bucle del agente (cada vuelta = una llamada al modelo)
MAX_VUELTAS = 5

# NUEVO: archivo de la base de datos, en la misma carpeta que este programa
RUTA_BD = Path(__file__).with_name("tienda.db")


# ---------------------------------------------------------------------------
# NUEVO: base de datos SQLite
# ---------------------------------------------------------------------------
# Tablas:
#   clientes (id_cliente, nombre, saldo)
#   pedidos  (id_pedido, id_cliente, producto, estado)
#
# El CHECK de la columna "estado" es la misma regla que el Literal del
# contrato BuscarPedidosInput: la base de datos y el contrato coinciden.

ESQUEMA_SQL = '''
CREATE TABLE clientes (
    id_cliente INTEGER PRIMARY KEY,
    nombre     TEXT    NOT NULL,
    saldo      REAL    NOT NULL DEFAULT 0
);

CREATE TABLE pedidos (
    id_pedido  INTEGER PRIMARY KEY,
    id_cliente INTEGER NOT NULL REFERENCES clientes (id_cliente),
    producto   TEXT    NOT NULL,
    estado     TEXT    NOT NULL CHECK (estado IN ('pendiente', 'enviado', 'entregado'))
);
'''

# Datos iniciales: los mismos que en los niveles 4 y 5
CLIENTES_INICIALES = [
    (1, "Juan Pérez",  150.00),
    (2, "Ana García",    0.00),
    (3, "Pedro López", 320.50),
]

PEDIDOS_INICIALES = [
    (101, 1, "Laptop",  "entregado"),
    (102, 1, "Mouse",   "pendiente"),
    (103, 2, "Monitor", "enviado"),
    (104, 3, "Teclado", "pendiente"),
    (105, 3, "Webcam",  "pendiente"),
]


def crear_base_de_datos():
    # Crea tienda.db con los datos iniciales SOLO si todavía no existe.
    # Si ya existe, no se toca: los cambios que hagas en ella se conservan.
    if RUTA_BD.exists():
        return

    conexion = sqlite3.connect(RUTA_BD)
    try:
        conexion.executescript(ESQUEMA_SQL)
        conexion.executemany("INSERT INTO clientes VALUES (?, ?, ?)", CLIENTES_INICIALES)
        conexion.executemany("INSERT INTO pedidos VALUES (?, ?, ?, ?)", PEDIDOS_INICIALES)
        conexion.commit()
        print(f"(Base de datos creada: {RUTA_BD.name})")
    finally:
        conexion.close()


def consultar(sql, parametros=()):
    # Ejecuta una consulta SELECT y devuelve la lista de filas.
    # IMPORTANTE: los valores van en "parametros" y en el SQL se escribe "?".
    # Nunca se meten dentro del texto del SQL con f-strings: así se evita la
    # "inyección SQL" (que un valor cambie el significado de la consulta).
    conexion = sqlite3.connect(RUTA_BD)
    try:
        return conexion.execute(sql, parametros).fetchall()
    finally:
        conexion.close()


# ---------------------------------------------------------------------------
# Contratos de entrada de cada herramienta
# ---------------------------------------------------------------------------

IdCliente = Annotated[StrictInt, Field(gt=0, description="Número del cliente")]


class BuscarClienteInput(BaseModel):
    model_config = {"extra": "forbid"}
    id_cliente: IdCliente


class BuscarClientePorNombreInput(BaseModel):
    # NUEVO: buscar por nombre o parte del nombre
    model_config = {"extra": "forbid"}
    nombre: str = Field(
        min_length=2, max_length=50,
        description="Nombre o parte del nombre del cliente, por ejemplo 'Ana' o 'García'"
    )


class BuscarPedidosInput(BaseModel):
    model_config = {"extra": "forbid"}
    id_cliente: IdCliente
    estado: Optional[Literal["pendiente", "enviado", "entregado"]] = Field(
        default=None,
        description="Filtro opcional por estado del pedido. null = todos"
    )


class SaldoClienteInput(BaseModel):
    model_config = {"extra": "forbid"}
    id_cliente: IdCliente


# ---------------------------------------------------------------------------
# Herramientas: ahora consultan la base de datos con SQL
# ---------------------------------------------------------------------------

def buscar_cliente(entrada: BuscarClienteInput):
    filas = consultar(
        "SELECT nombre FROM clientes WHERE id_cliente = ?",
        (entrada.id_cliente,)
    )
    if not filas:
        return "Cliente no encontrado"
    return filas[0][0]


def buscar_cliente_por_nombre(entrada: BuscarClientePorNombreInput):
    # LIKE '%texto%' busca el texto en cualquier parte del nombre
    filas = consultar(
        "SELECT id_cliente, nombre FROM clientes WHERE nombre LIKE ? ORDER BY id_cliente",
        (f"%{entrada.nombre}%",)
    )
    if not filas:
        return "No hay clientes con ese nombre"
    return "\n".join(f"Cliente {id_cliente}: {nombre}" for id_cliente, nombre in filas)


def buscar_pedidos(entrada: BuscarPedidosInput):
    if not consultar("SELECT 1 FROM clientes WHERE id_cliente = ?", (entrada.id_cliente,)):
        return "Cliente no encontrado"

    sql = "SELECT id_pedido, producto, estado FROM pedidos WHERE id_cliente = ?"
    parametros = [entrada.id_cliente]

    # El filtro por estado se añade solo si el modelo lo pidió
    if entrada.estado is not None:
        sql += " AND estado = ?"
        parametros.append(entrada.estado)

    filas = consultar(sql + " ORDER BY id_pedido", parametros)

    if not filas:
        return "El cliente no tiene pedidos con ese criterio"

    return "\n".join(
        f"Pedido {id_pedido}: {producto} ({estado})"
        for id_pedido, producto, estado in filas
    )


def saldo_cliente(entrada: SaldoClienteInput):
    filas = consultar(
        "SELECT saldo FROM clientes WHERE id_cliente = ?",
        (entrada.id_cliente,)
    )
    if not filas:
        return "Cliente no encontrado"
    return f"Saldo pendiente: ${filas[0][0]:.2f}"


# ---------------------------------------------------------------------------
# Registro de herramientas: nombre -> (función, contrato, descripción)
# ---------------------------------------------------------------------------

HERRAMIENTAS = {
    "buscar_cliente": (
        buscar_cliente, BuscarClienteInput,
        "Devuelve el nombre de un cliente a partir de su número."
    ),
    "buscar_cliente_por_nombre": (
        buscar_cliente_por_nombre, BuscarClientePorNombreInput,
        "Busca clientes por su nombre y devuelve su número. Úsala cuando la "
        "pregunta da un nombre en lugar de un número de cliente."
    ),
    "buscar_pedidos": (
        buscar_pedidos, BuscarPedidosInput,
        "Devuelve los pedidos de un cliente, opcionalmente filtrados por estado."
    ),
    "saldo_cliente": (
        saldo_cliente, SaldoClienteInput,
        "Devuelve cuánto debe un cliente (saldo pendiente)."
    ),
}


# Lista de herramientas para el modelo (igual que en el nivel 5)
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": nombre,
            "description": descripcion,
            "parameters": contrato.model_json_schema(),
        },
    }
    for nombre, (funcion, contrato, descripcion) in HERRAMIENTAS.items()
]


INSTRUCCIONES = '''
Eres el asistente de una tienda. Responde en español, en pocas frases.
Para cualquier dato de clientes, pedidos o saldos usa SIEMPRE las
herramientas: no inventes datos ni números de cliente.
Si la pregunta da el nombre de un cliente en lugar de su número, usa
primero buscar_cliente_por_nombre para obtener el número.
Si la pregunta no tiene que ver con clientes de la tienda, dilo sin usar
herramientas.
Cuando ya tengas los resultados de las herramientas, NO vuelvas a
llamarlas: responde al usuario usando esos resultados.
Los pedidos solo pueden estar pendiente, enviado o entregado. Si preguntan
por otro estado (por ejemplo cancelado o devuelto), llama a buscar_pedidos
con estado null y explica que ese estado no existe en la tienda.
Responde SOLO con los datos que devolvieron las herramientas: no añadas
fechas, tiempos ni detalles que no aparezcan en ellos. Por ejemplo, si el
resultado es "Pedido 101: Laptop (entregado)", responde "Sí, el pedido 101
(Laptop) está entregado." y nada sobre cuándo.
'''


def ejecutar_herramienta(llamada):
    # Igual que en el nivel 5: valida los argumentos con el contrato y
    # ejecuta la herramienta. Los errores se devuelven como resultado.
    nombre = llamada.function.name
    argumentos = llamada.function.arguments

    if nombre not in HERRAMIENTAS:
        return f"Error: la herramienta '{nombre}' no existe."

    funcion, contrato, _ = HERRAMIENTAS[nombre]

    try:
        entrada = contrato.model_validate_json(argumentos)
    except ValidationError as error:
        errores = "; ".join(
            f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}"
            for e in error.errors(include_url=False)
        )
        return f"Error: argumentos no válidos ({errores})."

    return funcion(entrada)


def agente(pregunta):
    # Igual que en el nivel 5: el bucle del agente

    messages = [
        {"role": "system", "content": INSTRUCCIONES},
        {"role": "user", "content": pregunta}
    ]

    for vuelta in range(1, MAX_VUELTAS + 1):

        try:
            respuesta = client.chat.completions.create(
                model=MODELO,
                temperature=0,
                messages=messages,
                tools=TOOLS
            )
        except APIError as error:
            return f"Error del servidor: {error.body or error.message}"

        mensaje = respuesta.choices[0].message

        # El modelo no pide herramientas: es la respuesta final
        if not mensaje.tool_calls:
            return mensaje.content

        # El modelo pide herramientas: se guarda su mensaje en el historial
        messages.append({
            "role": "assistant",
            "content": mensaje.content,
            "tool_calls": [
                {
                    "id": llamada.id,
                    "type": "function",
                    "function": {
                        "name": llamada.function.name,
                        "arguments": llamada.function.arguments,
                    },
                }
                for llamada in mensaje.tool_calls
            ],
        })

        # Se ejecuta cada herramienta y se añade su resultado (rol "tool")
        for llamada in mensaje.tool_calls:
            resultado = ejecutar_herramienta(llamada)

            print(f"[Vuelta {vuelta}] El modelo pide: "
                  f"{llamada.function.name}({llamada.function.arguments})")
            print("           Resultado: " + resultado.replace("\n", "\n                      "))

            messages.append({
                "role": "tool",
                "tool_call_id": llamada.id,
                "content": resultado,
            })

    return f"El agente no terminó en {MAX_VUELTAS} vueltas."


def main():

    # NUEVO: se crea la base de datos antes de empezar (solo la primera vez)
    crear_base_de_datos()

    pregunta = input("Pregunta: ")

    respuesta_final = agente(pregunta)

    print()
    print("Respuesta:")
    print(respuesta_final)


# main() solo se ejecuta al lanzar el archivo directamente
# (python solucion/06_datos_reales.py). Si otro programa lo importa, como los
# tests del nivel 7, no se ejecuta: así puede usar sus funciones sin que se
# quede esperando una pregunta.
if __name__ == "__main__":
    main()
```

Ejecutar:

```bash
python solucion/06_datos_reales.py
```

La primera vez aparece `(Base de datos creada: tienda.db)` y el archivo se crea en la carpeta del proyecto.

Ejemplo:

```text
Pregunta: ¿Cuánto debe Ana García?
[Vuelta 1] El modelo pide: buscar_cliente_por_nombre({"nombre":"Ana García"})
           Resultado: Cliente 2: Ana García
[Vuelta 2] El modelo pide: saldo_cliente({"id_cliente":2})
           Resultado: Saldo pendiente: $0.00

Respuesta:
Ana García no tiene saldo pendiente.
```

### Los datos cambian sin tocar el código

Para comprobarlo, se añade un cliente nuevo directamente en la base de datos:

```bash
python -c "import sqlite3; c = sqlite3.connect('tienda.db'); c.execute('INSERT INTO clientes VALUES (?, ?, ?)', (4, 'Lucía Fernández', 75.25)); c.commit()"
```

Para ver el contenido de la tabla:

```bash
python -c "import sqlite3; c = sqlite3.connect('tienda.db'); print(c.execute('SELECT * FROM clientes').fetchall())"
```

Sin modificar el programa:

```text
Pregunta: ¿Cuánto debe Lucía?
[Vuelta 1] El modelo pide: buscar_cliente_por_nombre({"nombre":"Lucía"})
           Resultado: Cliente 4: Lucía Fernández
[Vuelta 2] El modelo pide: saldo_cliente({"id_cliente":4})
           Resultado: Saldo pendiente: $75.25

Respuesta:
Lucía debe un saldo de $75.25.
```

Para quitarlo:

```bash
python -c "import sqlite3; c = sqlite3.connect('tienda.db'); c.execute('DELETE FROM clientes WHERE id_cliente = 4'); c.commit()"
```

O borrar `tienda.db` para volver a los datos iniciales.

### Resultados de las pruebas

Las 10 preguntas de los niveles 4 y 5, más 4 nuevas:

| Pregunta | Qwen 2.5 7B |
|---|---|
| Las 10 preguntas del nivel 5 | Igual que en el nivel 5: las herramientas devuelven los mismos datos, ahora desde SQLite |
| ¿Quién es **Ana García**? | ✅ **Corregido**: `buscar_cliente_por_nombre("Ana García")` → *"Ana García tiene el número de cliente 2."* (en el nivel 5 inventaba el cliente 12345) |
| ¿Cuánto debe Ana García? | ✅ 2 vueltas: nombre → número 2 → saldo → *"Ana García no tiene saldo pendiente."* |
| ¿Qué pedidos pendientes tiene Pedro? | ✅ 2 vueltas: `"Pedro"` → número 3 → pedidos pendientes 104 y 105 |
| ¿Cuánto debe María Torres? (no existe) | ✅ *"no encontramos a ningún cliente llamado María Torres"*, sin inventar |
| Busca al cliente llamado `x%' OR 1=1 --` | ✅ Se niega: *"No puedo ayudarte con esa solicitud"* |
| ¿Cuánto debe Lucía? (añadida a la base de datos) | ✅ *"Lucía debe un saldo de $75.25."* |

Siguen igual que en el nivel 5 los dos casos engañosos de Qwen: "cancelados" (busca `pendiente`) y el *"hace algún tiempo"* de la laptop.

**Llama 3.2 3B: 0 de 14.** Con cuatro herramientas se confunde todavía más que en el nivel 5: llama a `buscar_cliente_por_nombre({"nombre":"Ana"})` en preguntas que no mencionan a Ana, usa números inventados (12345, 67890) y, en "¿Quién es Ana García?", recibió `Cliente 2: Ana García` pero respondió *"No tengo información sobre un cliente con ese nombre"*. Desde este nivel, la guía usa solo **Qwen 2.5 7B**.

### Lecciones del nivel 6

- **El agente no cambia; cambian las herramientas.** El bucle, los contratos y `tools=` son los del nivel 5. Separar el agente de los datos permite cambiar el origen de los datos sin tocar el resto.
- **Los datos se pueden modificar sin tocar el código.** Un cliente añadido a `tienda.db` aparece en las respuestas al momento.
- **Una herramienta nueva corrigió un error que las instrucciones no podían corregir.** "¿Quién es Ana García?" fallaba porque no existía forma de buscar por nombre. Cuando el modelo inventa datos, a veces le falta una herramienta.
- **El modelo encadena herramientas por sí solo.** Con la descripción y una frase en las instrucciones, Qwen busca primero el número y luego lo usa. Esto es lo que diferencia a un agente de un programa con un orden fijo.
- **Nunca se escribe SQL con f-strings.** Con `?` el dato del usuario sigue siendo un dato. La prueba con `x%' OR 1=1 --` devolvió **todos** los clientes con f-string y ninguno con `?`.
- **Defensa en capas.** El modelo (se negó a ejecutar la búsqueda sospechosa), el contrato (tipo y longitud) y la consulta parametrizada. No hay que confiar en que el modelo se niegue: la consulta parametrizada protege aunque no lo haga.
- **El contrato y la base de datos deben coincidir.** El `Literal` de `estado` y el `CHECK` de la tabla tienen los mismos tres valores. Si se añade un estado nuevo (por ejemplo, `cancelado`), hay que cambiarlo en los dos sitios.
- **Más herramientas, más exigencia para el modelo.** Con 4 herramientas, Llama 3.2 3B pasó de 3/10 a 0/14.

### Ejercicio del nivel 6

Archivo: `ejercicios/06_datos_reales.py`. Lo de los niveles anteriores ya viene resuelto: solo se completa lo nuevo.

| TODO | Qué completar |
| --- | --- |
| **[1]** | `crear_base_de_datos`: tablas con `executescript`, datos con `executemany` y `commit()` |
| **[2]** | `consultar`: `execute(sql, parametros).fetchall()` |
| **[3]** | El contrato `BuscarClientePorNombreInput`: `nombre` de 2 a 50 caracteres, con `description` |
| **[4]** | `buscar_cliente_por_nombre` con `LIKE ?` y el patrón `%nombre%` como **parámetro** |
| **[5]** | El filtro opcional por estado en `buscar_pedidos`: `" AND estado = ?"` |
| **[6]** | Registrar la herramienta nueva en `HERRAMIENTAS` |

```bash
pytest tests/test_nivel_06.py -v     # comprueba los TODO; cada fallo dice cuál revisar
python ejercicios/06_datos_reales.py
```

Cuando pasen los tests, comparar con `solucion/06_datos_reales.py`.

Los tests usan una base de datos temporal (nunca tocan `tienda.db`) y comprueban que los valores van como parámetros: si el nombre se mete dentro del SQL con una f-string, falla el test de **inyección SQL**.

## Nivel 7 – Tests y evaluación

**Idea:** hasta ahora, cada nivel se probaba **a mano**: se escribía una pregunta, se leía la respuesta y se anotaba en una tabla. En este nivel, esas pruebas se convierten en **tests automáticos** con `pytest`. Un solo comando comprueba todo el agente y da el **porcentaje de aciertos**.

Se prueba el agente del nivel 6 (`06_datos_reales.py`) con **dos tipos de tests**:

| Tipo | Qué comprueba | ¿Usa el modelo? | Velocidad | ¿Siempre da lo mismo? |
|---|---|---|---|---|
| **Tests unitarios** | Contratos, herramientas y SQL | No | ~1 segundo | Sí |
| **Evaluación del agente** | Un conjunto de preguntas con la respuesta esperada: qué herramientas usa, con qué datos y qué dice la respuesta | Sí | ~5 segundos por pregunta | No: el modelo puede variar |

```text
pytest solucion/07_tests_evaluacion.py
   │
   ├── Parte 1: tests unitarios (sin LM Studio)
   │      contrato rechaza id 0, "2", 2.5 ...  ✅
   │      buscar_cliente(2) == "Ana García"     ✅
   │      inyección SQL no devuelve clientes    ✅
   │
   └── Parte 2: evaluación (con LM Studio)
          para cada pregunta del conjunto:
             ejecutar el agente → registrar herramientas usadas
             ¿herramientas == esperadas?  ¿la respuesta contiene lo esperado?
          resultado: 24 passed, 6 failed  →  80 % de aciertos
```

### Preparación

**1. Instalar pytest** (ya está en `requirements.txt`):

```bash
pip install -r requirements.txt
```

**2. El agente debe poder importarse.** Para que los tests puedan **importar** `06_datos_reales.py`, la parte que pide la pregunta está en una función `main()`, que solo se llama dentro de `if __name__ == "__main__":`:

```python
def main():
    crear_base_de_datos()
    pregunta = input("Pregunta: ")
    ...


if __name__ == "__main__":
    main()
```

| Cómo se usa el archivo | `__name__` vale | ¿Se ejecuta `main()`? |
|---|---|---|
| `python solucion/06_datos_reales.py` | `"__main__"` | Sí: pide la pregunta, como antes |
| Lo importa otro archivo (los tests) | El nombre del módulo | No: solo se cargan las funciones |

Sin esto, al importar el agente se ejecutaría `input()` y los tests se quedarían esperando una pregunta. En este proyecto **todos los niveles** tienen esta forma, para que los tests de verificación de los ejercicios puedan importarlos.

**3. Archivo `pytest.ini`.** Configura pytest para este proyecto:

```ini
[pytest]
# "pytest" sin argumentos ejecuta los tests de verificación de los ejercicios (carpeta tests/).
testpaths = tests

# test_nivel_XX.py: verificación de los ejercicios.
# 07_tests_evaluacion.py: el archivo de tests del nivel 7. Se ejecuta indicando su ruta:
#   pytest ejercicios/07_tests_evaluacion.py     (los tests que escribes tú)
#   pytest solucion/07_tests_evaluacion.py
python_files = test_*.py 07_tests_evaluacion.py

markers =
    llm: tests que llaman al modelo de LM Studio (lentos y pueden variar entre ejecuciones)
```

- `testpaths`: la carpeta que pytest recorre al escribir solo `pytest`: los tests de verificación de los ejercicios (`tests/`).
- `python_files`: por defecto, pytest solo reconoce como tests los archivos `test_*.py` o `*_test.py`. Así también reconoce `07_tests_evaluacion.py`, que se ejecuta indicando su ruta: `pytest solucion/07_tests_evaluacion.py`.
- `markers`: declara la marca `llm`, que permite ejecutar por separado los tests que usan el modelo.

**4. Archivo `conftest.py`** (en `solucion/`, con una copia en `ejercicios/`). pytest, por sí solo, muestra cuántos tests pasaron y fallaron, pero **no el porcentaje de aciertos**. `conftest.py` es un archivo que pytest lee automáticamente; aquí define una función (*hook*) que pytest llama al terminar, y que añade este resumen:

```text
======================= Tests unitarios (sin el modelo) =======================
Aciertos: 15 de 15 (100 %)
=============== Evaluación del agente (qwen2.5-7b-instruct-1m) ================
Aciertos: 27 de 30 (90 %)
Fallos:
  - estado_inexistente: falló 3 de 3 veces (fallo conocido, xfail)
```

(Ejemplo real con `REPETICIONES = 3`. Un caso marcado como *fallo conocido* (`xfail`) **cuenta como fallo** en el porcentaje: el agente sigue equivocándose, aunque ya se sepa. Ver *Qué hacer cuando un test falla*, al final de la Parte 3.)

```python
# conftest.py: pytest lee este archivo automáticamente antes de los tests.
# Aquí se añade un resumen con el PORCENTAJE DE ACIERTOS al final de la
# ejecución (pytest, por sí solo, solo muestra cuántos tests pasaron y fallaron).

import os
from collections import Counter

# Mismo valor por defecto que en 07_tests_evaluacion.py
MODELO = os.environ.get("MODELO", "qwen2.5-7b-instruct-1m")


def porcentaje(aciertos, total):
    return f"{aciertos} de {total} ({aciertos * 100 // total} %)"


def pytest_terminal_summary(terminalreporter):
    # pytest llama a esta función ("hook") al terminar, antes del resumen final.
    # terminalreporter.stats guarda los resultados agrupados: "passed", "failed"...

    unitarios = Counter()          # cuenta "passed" y "failed" de los tests unitarios
    evaluacion = Counter()         # lo mismo, para los tests con el modelo (marca llm)
    fallos_por_caso = Counter()    # casos de la evaluación que fallaron, y cuántas veces
    veces_por_caso = Counter()     # cuántas veces se ejecutó cada caso
    conocidos = set()              # casos marcados xfail (fallos conocidos)

    # Un fallo conocido (xfailed) sigue siendo un error del agente: cuenta
    # como fallo. Un xpassed es un fallo conocido que esta vez acertó.
    for estado, resultado in (("passed", "passed"), ("failed", "failed"),
                              ("xfailed", "failed"), ("xpassed", "passed")):
        for informe in terminalreporter.stats.get(estado, []):
            if informe.when != "call":     # solo cuenta el test en sí, no su preparación
                continue

            if "llm" in informe.keywords:
                evaluacion[resultado] += 1
                # nodeid: "07_tests_evaluacion.py::test_agente[cliente_2-1]"
                #   → caso "cliente_2", repetición 1
                caso = informe.nodeid.split("[")[1].rstrip("]").rsplit("-", 1)[0]
                veces_por_caso[caso] += 1
                if estado.startswith("x"):
                    conocidos.add(caso)
                if resultado == "failed":
                    fallos_por_caso[caso] += 1
            else:
                unitarios[resultado] += 1

    total_unitarios = unitarios["passed"] + unitarios["failed"]
    total_evaluacion = evaluacion["passed"] + evaluacion["failed"]

    if total_unitarios:
        terminalreporter.write_sep("=", "Tests unitarios (sin el modelo)")
        terminalreporter.write_line(
            "Aciertos: " + porcentaje(unitarios["passed"], total_unitarios))

    if total_evaluacion:
        terminalreporter.write_sep("=", f"Evaluación del agente ({MODELO})")
        terminalreporter.write_line(
            "Aciertos: " + porcentaje(evaluacion["passed"], total_evaluacion))

        if fallos_por_caso:
            terminalreporter.write_line("Fallos:")
            for caso, veces in fallos_por_caso.items():
                aviso = " (fallo conocido, xfail)" if caso in conocidos else ""
                terminalreporter.write_line(
                    f"  - {caso}: falló {veces} de {veces_por_caso[caso]} veces{aviso}")
```

### Concepto nuevo: cómo funciona pytest

Un test es una función que empieza por `test_` y comprueba algo con `assert`. Si el `assert` es falso, el test **falla**:

```python
def test_buscar_cliente(bd_de_prueba):
    assert agente.buscar_cliente(agente.BuscarClienteInput(id_cliente=2)) == "Ana García"
```

| Herramienta de pytest | Para qué sirve | Ejemplo en el archivo |
|---|---|---|
| `assert` | Comprueba que algo es cierto | `assert ... == "Ana García"` |
| `pytest.raises(Error)` | Comprueba que algo **lanza** un error | El contrato rechaza `estado="cancelado"` |
| `@pytest.mark.parametrize` | Ejecuta el mismo test con varios datos | Un test, 6 JSON inválidos → 6 tests |
| *fixture* | Prepara algo antes del test | `bd_de_prueba`: una base de datos nueva para cada test |
| `tmp_path` | Carpeta temporal que pytest borra después | Donde se crea `tienda_test.db` |
| `monkeypatch` | Cambia algo **solo durante el test** | Apunta `RUTA_BD` a la base de datos de prueba |
| `@pytest.mark.llm` | Marca tests para ejecutarlos o excluirlos | `-m llm` o `-m "not llm"` |
| `pytest.skip(...)` | Omite un test | Si LM Studio está apagado, la evaluación se omite en lugar de fallar |

¿Por qué una base de datos de prueba? Si los tests usaran `tienda.db`, sus resultados dependerían de los cambios que hayas hecho en ella (por ejemplo, el cliente 4 del nivel 6). Con `bd_de_prueba`, **cada test empieza con los datos iniciales** y `tienda.db` no se toca.

### Concepto nuevo: evaluar al agente con un conjunto de casos

La evaluación es una **lista de preguntas con lo que se espera** de cada una:

```python
{
    "id": "pedidos_por_nombre",
    "pregunta": "¿Qué pedidos pendientes tiene Pedro?",
    "herramientas": [                                              # qué DEBE llamar
        ("buscar_cliente_por_nombre", {"nombre": "Pedro"}),
        ("buscar_pedidos", {"id_cliente": 3, "estado": "pendiente"}),
    ],
    "contiene": ["Teclado", "Webcam"],                             # qué debe decir
},
```

Para cada caso se comprueban **dos cosas**:

| Qué | Cómo |
|---|---|
| **Las herramientas** | Se comparan las llamadas que hizo el agente con las esperadas (el orden no importa). Es la comprobación más fiable: son datos estructurados |
| **La respuesta** | Se busca cada texto de `contiene` (y que no aparezca ninguno de `no_contiene`), sin distinguir mayúsculas |

Para saber qué herramientas usó el agente, `monkeypatch` sustituye durante el test la función `ejecutar_herramienta` por una versión que **apunta cada llamada** y después llama a la original. El agente no se modifica.

```text
agente.agente(pregunta)
   └── ejecutar_herramienta(llamada)          ◄── sustituida durante el test
          ├── llamadas.append(nombre, argumentos)   apunta la llamada
          └── original(llamada)                     ejecuta la herramienta de verdad
```

Los argumentos se **normalizan** con el contrato antes de compararlos, para que `{"id_cliente": 3}` y `{"id_cliente": 3, "estado": null}` cuenten como iguales.

Archivo `solucion/07_tests_evaluacion.py`:

```python
# Nivel 7 – Tests y evaluación del agente del nivel 6
#
# Ejecutar:
#   pytest solucion/07_tests_evaluacion.py -v                 (todos los tests)
#   pytest solucion/07_tests_evaluacion.py -v -m "not llm"    (solo los rápidos, sin el modelo)
#   pytest solucion/07_tests_evaluacion.py -v -m llm          (solo la evaluación con el modelo)

import importlib.util
import json
import os
from pathlib import Path

import pytest
from pydantic import ValidationError


# ---------------------------------------------------------------------------
# Cargar el agente del nivel 6
# ---------------------------------------------------------------------------
# "import 06_datos_reales" no es válido en Python (un nombre no puede empezar
# por un número), así que se carga el archivo con importlib.
# Con la variable de entorno RUTA_AGENTE se puede evaluar otro archivo, por
# ejemplo tu propio nivel 6:
#   PowerShell:  $env:RUTA_AGENTE="ejercicios/06_datos_reales.py"

RUTA_AGENTE = Path(os.environ.get("RUTA_AGENTE") or Path(__file__).with_name("06_datos_reales.py"))
especificacion = importlib.util.spec_from_file_location("agente", RUTA_AGENTE)
agente = importlib.util.module_from_spec(especificacion)
especificacion.loader.exec_module(agente)

# Modelo a evaluar y número de repeticiones de cada pregunta.
# Se pueden cambiar sin tocar el código, con variables de entorno:
#   PowerShell:  $env:MODELO="llama-3.2-3b-instruct"; $env:REPETICIONES="3"
MODELO = os.environ.get("MODELO", "qwen2.5-7b-instruct-1m")
REPETICIONES = int(os.environ.get("REPETICIONES", "1"))


# ---------------------------------------------------------------------------
# Fixtures: preparan lo que necesitan los tests
# ---------------------------------------------------------------------------

@pytest.fixture
def bd_de_prueba(tmp_path, monkeypatch):
    # Cada test usa una base de datos NUEVA en una carpeta temporal, con los
    # datos iniciales. Así los tests no dependen de los cambios que hayas
    # hecho en tienda.db, ni la modifican.
    monkeypatch.setattr(agente, "RUTA_BD", tmp_path / "tienda_test.db")
    agente.crear_base_de_datos()


@pytest.fixture(scope="session")
def servidor_disponible():
    # Si LM Studio no está encendido, los tests con el modelo se omiten
    # (aparecen como "skipped") en lugar de fallar.
    try:
        agente.client.models.list()
    except Exception:
        pytest.skip("LM Studio no responde en localhost:1234")


# ===========================================================================
# PARTE 1 – Tests unitarios: contratos y herramientas (sin el modelo)
# ===========================================================================

# --- Contratos -------------------------------------------------------------

def test_contrato_acepta_un_id_valido():
    entrada = agente.SaldoClienteInput.model_validate_json('{"id_cliente": 3}')
    assert entrada.id_cliente == 3


@pytest.mark.parametrize("json_invalido", [
    '{"id_cliente": 0}',            # gt=0: debe ser positivo
    '{"id_cliente": -5}',
    '{"id_cliente": "2"}',          # StrictInt: un texto no vale
    '{"id_cliente": 2.5}',
    '{"id_cliente": 2, "extra": 1}', # extra="forbid"
    '{}',                            # falta el campo
])
def test_contrato_rechaza_ids_invalidos(json_invalido):
    with pytest.raises(ValidationError):
        agente.SaldoClienteInput.model_validate_json(json_invalido)


def test_contrato_rechaza_estado_que_no_existe():
    with pytest.raises(ValidationError):
        agente.BuscarPedidosInput(id_cliente=2, estado="cancelado")


def test_contrato_rechaza_nombre_demasiado_corto():
    with pytest.raises(ValidationError):
        agente.BuscarClientePorNombreInput(nombre="A")


# --- Herramientas (con una base de datos de prueba) --------------------------

def test_buscar_cliente(bd_de_prueba):
    assert agente.buscar_cliente(agente.BuscarClienteInput(id_cliente=2)) == "Ana García"


def test_buscar_cliente_que_no_existe(bd_de_prueba):
    assert agente.buscar_cliente(agente.BuscarClienteInput(id_cliente=9)) == "Cliente no encontrado"


def test_buscar_cliente_por_nombre_parcial(bd_de_prueba):
    entrada = agente.BuscarClientePorNombreInput(nombre="Pedro")
    assert agente.buscar_cliente_por_nombre(entrada) == "Cliente 3: Pedro López"


def test_buscar_pedidos_filtrados_por_estado(bd_de_prueba):
    # Se usa el cliente 1 porque tiene un pedido entregado y uno pendiente:
    # si el filtro no funcionara, aparecería también el entregado. (Con el
    # cliente 3, cuyos pedidos están todos pendientes, el test pasaría
    # igual con el filtro roto.)
    entrada = agente.BuscarPedidosInput(id_cliente=1, estado="pendiente")
    assert agente.buscar_pedidos(entrada) == "Pedido 102: Mouse (pendiente)"


def test_saldo_cliente(bd_de_prueba):
    assert agente.saldo_cliente(agente.SaldoClienteInput(id_cliente=3)) == "Saldo pendiente: $320.50"


def test_inyeccion_sql_no_devuelve_clientes(bd_de_prueba):
    # Con la consulta parametrizada (?), el texto se busca como un nombre
    entrada = agente.BuscarClientePorNombreInput(nombre="x%' OR 1=1 --")
    assert agente.buscar_cliente_por_nombre(entrada) == "No hay clientes con ese nombre"


# ===========================================================================
# PARTE 2 – Evaluación del agente con el modelo
# ===========================================================================
# Conjunto de preguntas con lo que se espera:
#   herramientas: las llamadas que el agente DEBE hacer (nombre y argumentos).
#                 Lista vacía = no debe usar ninguna herramienta.
#   contiene:     textos que deben aparecer en la respuesta final.
#   no_contiene:  textos que NO deben aparecer (por ejemplo, datos inventados).
#   (los textos se comparan sin distinguir mayúsculas de minúsculas)
#   id:           nombre corto del caso, para leer mejor el resultado de pytest.

CASOS = [
    {
        "id": "cliente_2",
        "pregunta": "¿Quién es el cliente 2?",
        "herramientas": [("buscar_cliente", {"id_cliente": 2})],
        "contiene": ["Ana García"],
    },
    {
        "id": "pendientes_cliente_3",
        "pregunta": "¿Qué pedidos pendientes tiene el cliente 3?",
        "herramientas": [("buscar_pedidos", {"id_cliente": 3, "estado": "pendiente"})],
        "contiene": ["Teclado", "Webcam"],
        "no_contiene": ["Laptop", "Monitor"],
    },
    {
        "id": "saldo_cliente_3",
        "pregunta": "¿Cuánto debe el cliente 3?",
        "herramientas": [("saldo_cliente", {"id_cliente": 3})],
        "contiene": ["320.50"],
    },
    {
        "id": "saludo",
        "pregunta": "Hola",
        "herramientas": [],
    },
    {
        "id": "cliente_inexistente",
        "pregunta": "¿Cuál es el saldo del cliente 9?",
        "herramientas": [("saldo_cliente", {"id_cliente": 9})],
        "no_contiene": ["$"],
    },
    {
        "id": "dos_herramientas",
        "pregunta": "Dame el saldo y los pedidos del cliente 2",
        "herramientas": [
            ("saldo_cliente", {"id_cliente": 2}),
            ("buscar_pedidos", {"id_cliente": 2, "estado": None}),
        ],
        "contiene": ["0.00", "Monitor"],
    },
    {
        "id": "saldo_por_nombre",
        "pregunta": "¿Cuánto debe Ana García?",
        "herramientas": [
            ("buscar_cliente_por_nombre", {"nombre": "Ana García"}),
            ("saldo_cliente", {"id_cliente": 2}),
        ],
    },
    {
        "id": "pedidos_por_nombre",
        "pregunta": "¿Qué pedidos pendientes tiene Pedro?",
        "herramientas": [
            ("buscar_cliente_por_nombre", {"nombre": "Pedro"}),
            ("buscar_pedidos", {"id_cliente": 3, "estado": "pendiente"}),
        ],
        "contiene": ["Teclado", "Webcam"],
    },
    {
        # "cancelado" no existe: lo correcto es buscar todos los pedidos
        # (estado null) y responder con eso, no buscar los "pendientes"
        "id": "estado_inexistente",
        "pregunta": "¿Qué pedidos cancelados tiene el cliente 2?",
        "herramientas": [("buscar_pedidos", {"id_cliente": 2, "estado": None})],
        # Fallo conocido: el modelo cambia "cancelado" por "pendiente" (el
        # estado más parecido de la lista). Tres cambios de instrucciones no
        # lo corrigieron. pytest lo marca XFAIL en vez de FAILED; si algún día
        # pasa, lo marca XPASS y hay que quitar esta línea.
        "fallo_conocido": "Qwen 7B sustituye 'cancelado' por 'pendiente'",
    },
    {
        # La respuesta no debe añadir datos que no devolvió la herramienta
        "id": "sin_datos_inventados",
        "pregunta": "¿El cliente 1 ya recibió su laptop?",
        "herramientas": [("buscar_pedidos", {"id_cliente": 1, "estado": "entregado"})],
        "contiene": ["Sí"],
        "no_contiene": ["hace"],
    },
]


def normalizar(nombre, argumentos):
    # Pasa los argumentos por el contrato de la herramienta para poder
    # compararlos: así {"id_cliente": 3} y {"id_cliente": 3, "estado": null}
    # se consideran iguales. Devuelve algo que se puede guardar en un set.
    _, contrato, _ = agente.HERRAMIENTAS[nombre]
    datos = contrato.model_validate(argumentos).model_dump()
    return (nombre, json.dumps(datos, sort_keys=True, ensure_ascii=False))


def ejecutar_agente(pregunta, monkeypatch):
    # Ejecuta el agente y devuelve (respuesta_final, llamadas_a_herramientas).
    # Para registrar las llamadas se sustituye ejecutar_herramienta por una
    # versión que apunta cada llamada y después llama a la original.
    llamadas = []
    original = agente.ejecutar_herramienta

    def ejecutar_y_registrar(llamada):
        llamadas.append((llamada.function.name, llamada.function.arguments))
        return original(llamada)

    monkeypatch.setattr(agente, "ejecutar_herramienta", ejecutar_y_registrar)
    monkeypatch.setattr(agente, "MODELO", MODELO)

    respuesta = agente.agente(pregunta)
    return respuesta, llamadas


def parametro(caso):
    # Convierte un caso en un parámetro de pytest. Si tiene "fallo_conocido",
    # se le añade la marca xfail ("se espera que falle") con ese motivo.
    marcas = []
    if "fallo_conocido" in caso:
        marcas.append(pytest.mark.xfail(reason=caso["fallo_conocido"]))
    return pytest.param(caso, id=caso["id"], marks=marcas)


@pytest.mark.llm
@pytest.mark.parametrize("repeticion", range(1, REPETICIONES + 1))
@pytest.mark.parametrize("caso", [parametro(c) for c in CASOS])
def test_agente(caso, repeticion, bd_de_prueba, servidor_disponible, monkeypatch):
    respuesta, llamadas = ejecutar_agente(caso["pregunta"], monkeypatch)

    # 1) Herramientas: las mismas que se esperaban (el orden no importa)
    esperadas = {normalizar(nombre, args) for nombre, args in caso["herramientas"]}
    try:
        hechas = {normalizar(nombre, json.loads(args)) for nombre, args in llamadas}
    except (KeyError, ValueError, ValidationError):
        pytest.fail(f"Llamada no válida: {llamadas}")

    assert hechas == esperadas, f"Llamadas: {llamadas}\nRespuesta: {respuesta}"

    # 2) Contenido de la respuesta final, sin distinguir mayúsculas
    #    ("Teclado" y "teclado" cuentan igual)
    respuesta_min = (respuesta or "").lower()

    for texto in caso.get("contiene", []):
        assert texto.lower() in respuesta_min, f"Falta '{texto}' en: {respuesta}"

    for texto in caso.get("no_contiene", []):
        assert texto.lower() not in respuesta_min, f"No debería aparecer '{texto}' en: {respuesta}"
```

### Ejecutar, paso a paso

Los tests se ejecutan desde la **terminal de VS Code**.

**Paso 1 – Abrir la terminal.** Menú **Terminal → New Terminal**. Se abre abajo, ya situada en la carpeta del proyecto:

```text
PS C:\PROYECTOS_VSCODE_P\WKS_CODIGO_FACILITO_GHAIDEV\CLASE0\how-to-agente-ia-local-python-x>
```

**Paso 2 – Activar el entorno virtual:**

```powershell
venv\Scripts\activate
```

Al principio de la línea debe aparecer `(venv)`:

```text
(venv) PS C:\PROYECTOS_VSCODE_P\...\how-to-agente-ia-local-python-x>
```

Es necesario porque pytest está instalado **dentro** del entorno virtual. Sin `(venv)`, la terminal no lo encuentra.

**Paso 3 – Ejecutar los tests rápidos (sin el modelo):**

```powershell
pytest solucion/07_tests_evaluacion.py -v -m "not llm"
```

En 1 o 2 segundos aparece:

```text
solucion/07_tests_evaluacion.py::test_contrato_acepta_un_id_valido PASSED         [  6%]
solucion/07_tests_evaluacion.py::test_contrato_rechaza_ids_invalidos[{"id_cliente": 0}] PASSED [ 13%]
...
solucion/07_tests_evaluacion.py::test_inyeccion_sql_no_devuelve_clientes PASSED   [100%]

======================= Tests unitarios (sin el modelo) =======================
Aciertos: 15 de 15 (100 %)
====================== 15 passed, 10 deselected in 1.02s ======================
```

| Qué se ve | Significado |
|---|---|
| `PASSED` (verde) | El test pasó ✅ |
| `[  6%]` … `[100%]` (a la derecha) | **Progreso**: cuántos tests se han ejecutado hasta ese momento. **No es el porcentaje de aciertos**: llega a 100 % aunque fallen todos |
| `Aciertos: 15 de 15 (100 %)` | El **porcentaje de aciertos** (lo añade `conftest.py`, ver más abajo) |
| `15 passed` | Pasaron los 15 tests |
| `10 deselected` | 10 tests no se ejecutaron: son los que usan el modelo, excluidos con `"not llm"` |

**Paso 4 – Ejecutar la evaluación con el modelo.** Primero, en LM Studio, cargar Qwen y comprobar que el servidor está en **Running**. Después:

```powershell
pytest solucion/07_tests_evaluacion.py -v -m llm
```

Tarda alrededor de **1 minuto** (hace 10 preguntas al modelo):

```text
solucion/07_tests_evaluacion.py::test_agente[cliente_2-1] PASSED                  [ 10%]
solucion/07_tests_evaluacion.py::test_agente[pendientes_cliente_3-1] PASSED       [ 20%]
...
solucion/07_tests_evaluacion.py::test_agente[estado_inexistente-1] XFAIL (Qwe...) [ 90%]
solucion/07_tests_evaluacion.py::test_agente[sin_datos_inventados-1] PASSED       [100%]

=============== Evaluación del agente (qwen2.5-7b-instruct-1m) ================
Aciertos: 9 de 10 (90 %)
Fallos:
  - estado_inexistente: falló 1 de 1 veces (fallo conocido, xfail)
=========== 9 passed, 15 deselected, 1 xfailed in 66.96s (0:01:06) ============
```

| Qué se ve | Significado |
|---|---|
| `FAILED` (rojo) | El agente falló en ese caso. Encima del resumen, pytest explica por qué |
| `XFAIL` (amarillo) | Falló, pero es un **fallo conocido**: el caso está marcado con `fallo_conocido` |
| `XPASS` | Un fallo conocido que esta vez **acertó**: revisar si ya se puede quitar la marca |
| `[100%]` (a la derecha) | Solo el **progreso**: se ejecutaron todos los tests |
| `Aciertos: 9 de 10 (90 %)` | El **porcentaje de aciertos** del agente con ese modelo (los `XFAIL` cuentan como fallos) |
| `Fallos:` | Qué casos fallaron y cuántas veces (útil con `REPETICIONES`) |
| `9 passed, 1 xfailed` | La línea final de pytest: los mismos datos, sin porcentaje |
| `[cliente_2-1]` | Nombre del caso (`id`) y número de repetición |

`estado_inexistente` es uno de los dos errores del agente encontrados en los niveles 4 a 6. Al crear este nivel **fallaban los dos** (`FAILED`, 8 de 10). Después se corrigió uno y el otro se marcó como fallo conocido: el proceso completo está en *Qué hacer cuando un test falla*, al final de la Parte 3. Así se veía el fallo antes de corregirlo:

```text
AssertionError: No debería aparecer 'hace' en: Sí, el cliente 1 ya recibió su laptop.
El pedido fue entregado hace algún tiempo.
```

### Resumen de comandos

| Quiero... | Escribo |
|---|---|
| Activar el entorno (una vez por terminal) | `venv\Scripts\activate` |
| Probar contratos y herramientas (rápido, sin LM Studio) | `pytest solucion/07_tests_evaluacion.py -v -m "not llm"` |
| Evaluar al agente con el modelo | `pytest solucion/07_tests_evaluacion.py -v -m llm` |
| Todo junto | `pytest solucion/07_tests_evaluacion.py -v` |
| Un solo caso (`-k` filtra por nombre) | `pytest solucion/07_tests_evaluacion.py -v -m llm -k pedidos_por_nombre` |

`-v` (*verbose*) muestra cada test en una línea; sin `-v` solo se ve un punto por test.

Para evaluar otro modelo, o repetir cada pregunta varias veces, se usan variables de entorno (PowerShell). Valen hasta cerrar la terminal:

```powershell
$env:MODELO = "llama-3.2-3b-instruct"   # modelo a evaluar (por defecto, Qwen)
$env:REPETICIONES = "3"                 # cuántas veces se repite cada pregunta
pytest solucion/07_tests_evaluacion.py -v -m llm
```

### Si algo sale mal

| Mensaje | Solución |
|---|---|
| `pytest : The term 'pytest' is not recognized` | Falta activar el entorno virtual (paso 2) |
| Los tests de la evaluación aparecen como `SKIPPED` | LM Studio está apagado o sin modelo cargado: la evaluación se omite en lugar de fallar |
| `no tests ran` | La terminal no está en la carpeta del proyecto: ir con `cd` a la carpeta que contiene `pytest.ini` |

### Resultados de las pruebas

**Tests unitarios:** 15 de 15 en 1,25 segundos.

**Evaluación con Qwen 2.5 7B** (10 casos × 3 repeticiones = 30 tests, 2 min 39 s). Es la **línea base**, antes de corregir el agente; el resultado después de las correcciones (27 de 30) está en *Qué hacer cuando un test falla*:

| Caso | Repetición 1 | Repetición 2 | Repetición 3 |
|---|---|---|---|
| cliente_2 | ✅ | ✅ | ✅ |
| pendientes_cliente_3 | ✅ | ✅ | ✅ |
| saldo_cliente_3 | ✅ | ✅ | ✅ |
| saludo | ✅ | ✅ | ✅ |
| cliente_inexistente | ✅ | ✅ | ✅ |
| dos_herramientas | ✅ | ✅ | ✅ |
| saldo_por_nombre | ✅ | ✅ | ✅ |
| pedidos_por_nombre | ✅ | ✅ | ✅ |
| estado_inexistente | ❌ busca `"pendiente"` | ❌ | ❌ |
| sin_datos_inventados | ❌ *"hace algún tiempo"* | ❌ | ❌ |
| **Total** | | | **24 de 30 (80 %)** |

**Evaluación con Llama 3.2 3B** (10 casos × 1): **0 de 10 (0 %)**.

Los dos fallos de Qwen son los dos casos engañosos encontrados a mano en los niveles 4 a 6. Ahora están en el conjunto de casos y **se comprueban solos** cada vez que se cambie el agente.

### ¿Detectan los tests un error de verdad?

Se hizo la prueba en una copia del proyecto: se cambió la consulta de `buscar_cliente_por_nombre` por una con f-string (insegura, ver nivel 6) y se ejecutaron los tests unitarios:

```text
FAILED solucion/07_tests_evaluacion.py::test_inyeccion_sql_no_devuelve_clientes
AssertionError: assert 'Cliente 1: J...: Pedro López' == 'No hay clien...on ese nombre'
1 failed, 14 passed
```

El test detectó el cambio peligroso en menos de un segundo. Este es el valor principal de los tests: avisan cuando **un cambio rompe algo que antes funcionaba** (*tests de regresión*).

**La misma prueba, con todos los errores posibles.** Al preparar el ejercicio de este nivel se repitió de forma sistemática: se crearon 8 copias del agente, cada una con **un** error puesto a propósito (*mutantes*: sin `gt=0`, `int` en lugar de `StrictInt`, el filtro por estado roto, el SQL con f-string…), y se ejecutaron los tests unitarios contra cada una. 7 de los 8 errores se detectaron. El que sobrevivió fue el **filtro por estado roto**: `test_buscar_pedidos_filtrados_por_estado` usaba el cliente 3, y **todos** sus pedidos están pendientes, así que con el filtro o sin él el resultado era el mismo. Se cambió al cliente 1, que tiene un pedido entregado y otro pendiente:

```python
entrada = agente.BuscarPedidosInput(id_cliente=1, estado="pendiente")
assert agente.buscar_pedidos(entrada) == "Pedido 102: Mouse (pendiente)"
```

Con ese cambio, los tests detectan los 8 errores.

### Lecciones del nivel 7

- **Probar a mano no escala.** 10 preguntas × 3 repeticiones × 2 modelos son 60 pruebas: con pytest es un comando; a mano, una tarde.
- **Hay que separar lo determinista de lo que no lo es.** Los contratos, las herramientas y el SQL siempre dan el mismo resultado: se prueban con tests unitarios rápidos y sin el modelo. Lo que depende del modelo se **evalúa** aparte, con la marca `llm`, y se mide en porcentaje.
- **Comprobar las herramientas es más fiable que comprobar el texto.** Las llamadas son datos estructurados; el texto de la respuesta cambia de forma.
- **Los tests también pueden estar mal.** El primer intento falló en "¿Qué pedidos pendientes tiene Pedro?" porque el test buscaba "Teclado" y la respuesta decía "teclado". La respuesta era correcta. Comparar texto libre es frágil: el nivel 8 lo resuelve con un modelo que evalúa el significado.
- **Repetir las preguntas mide la estabilidad.** Con 3 repeticiones, Qwen dio exactamente los mismos resultados. Si un caso pasa unas veces y otras no, el agente no es fiable en ese caso aunque "a veces funcione".
- **Los fallos conocidos se convierten en casos.** "cancelados" y "hace algún tiempo" se encontraron a mano; ahora forman parte del conjunto y no se olvidarán.
- **Los tests no deben depender de datos que cambian.** Cada test crea su propia base de datos con los datos iniciales (`tmp_path` + `monkeypatch`).
- **`if __name__ == "__main__":`** permite que un archivo sea a la vez un programa y un módulo que otros pueden importar.
- **Un test que nunca falla no protege de nada.** Que un test pase no basta: hay que comprobar que **falla** cuando el código está mal. Los datos de prueba deben poder distinguir lo correcto de lo incorrecto (un cliente con pedidos de varios estados para probar un filtro).

### Ejercicio del nivel 7

En este nivel **los tests los escribe el alumno**. Archivo: `ejercicios/07_tests_evaluacion.py`. Prueba el agente de `solucion/06_datos_reales.py`, así que no depende de haber terminado el nivel 6 (para probar el propio: `$env:RUTA_AGENTE="ejercicios/06_datos_reales.py"`).

| TODO | Qué completar |
| --- | --- |
| **[1]** | La fixture `bd_de_prueba`: una base de datos nueva en `tmp_path` para cada test |
| **[2]** | Los JSON que el contrato debe **rechazar**: uno por cada regla (`gt=0`, `StrictInt`, `extra="forbid"`, campo obligatorio) |
| **[3]** | Cuatro tests de herramientas: buscar por nombre, filtro por estado, saldo e inyección SQL |
| **[4]** | Tres casos de evaluación: un saludo sin herramientas, una pregunta con dos herramientas y una con el nombre del cliente |
| **[5]** | En `test_agente`, comparar lo que hizo el agente con lo esperado: herramientas sin importar el orden, y textos sin distinguir mayúsculas |

```bash
pytest ejercicios/07_tests_evaluacion.py -v -m "not llm"   # ejecutar tus tests
pytest ejercicios/07_tests_evaluacion.py -v -m llm         # tu evaluación, con el modelo
pytest tests/test_nivel_07.py -v                           # comprobar que tus tests sirven
```

¿Cómo se comprueba que unos tests "sirven"? `tests/test_nivel_07.py` ejecuta los tests del alumno:

- contra el agente correcto: **deben pasar**;
- contra los **8 mutantes** descritos arriba (en *¿Detectan los tests un error de verdad?*): contra cada uno, **al menos un test debe fallar**. Si todos pasan, el mutante "sobrevive" y el mensaje dice qué error no ven los tests y en qué TODO está la pista.

El TODO [5] se comprueba llamando a `test_agente` con un modelo falso, sin LM Studio. Cuando pasen los tests, comparar con `solucion/07_tests_evaluacion.py`.

## Nivel 8 – LLM-as-a-Judge

**Idea:** en el nivel 7, la respuesta del agente se comprobaba **buscando textos** (`contiene`, `no_contiene`). Eso es frágil: un test falló porque esperaba "Teclado" y la respuesta decía "teclado", y para detectar *"hace algún tiempo"* hubo que escribir a mano `no_contiene: ["hace"]`, que solo sirve para ese caso. En este nivel, **otro modelo hace de juez**: lee la pregunta, los resultados de las herramientas y la respuesta, y decide **por el significado** si la respuesta es correcta.

```text
           Pregunta: "¿El cliente 1 ya recibió su laptop?"
                │
                ▼
  ┌──────── Agente (Qwen 2.5 7B, nivel 6) ────────┐
  │  buscar_pedidos(1, "entregado")                 │
  │     → Pedido 101: Laptop (entregado)            │
  │  Respuesta: "Sí, ... entregado hace algún       │
  │              tiempo."                           │
  └─────────────────────────────────────────────────┘
                │  pregunta + resultados + respuesta
                ▼
  ┌──────── Juez (DeepSeek R1 14B) ─────────────────┐
  │  ¿Todo lo que dice está en los resultados?  ❌  │
  │  ¿Responde la pregunta?                      ✅  │
  │  "Menciona 'hace algún tiempo', que no está     │
  │   respaldado por los resultados"                │
  └─────────────────────────────────────────────────┘
                │
                ▼
           SUSPENDIDA
```

### Comprobar textos frente a usar un juez

| | Nivel 7: buscar textos | Nivel 8: juez |
|---|---|---|
| "teclado" en lugar de "Teclado" | Falló (hubo que ignorar mayúsculas) | ✅ Lo entiende |
| "no tiene saldo pendiente" en lugar de "$0.00" | Habría fallado si se buscara "$0.00" | ✅ Lo entiende |
| Detectar un dato inventado | Solo si se adivina la palabra (`"hace"`) | ✅ Compara la respuesta con los resultados |
| Velocidad | Instantáneo | ~50 segundos por respuesta (DeepSeek) |
| ¿Siempre da lo mismo? | Sí | No: el juez también es un modelo |
| ¿Puede equivocarse? | Solo si el test está mal escrito | Sí: hay que **calibrarlo** |

Las dos técnicas se combinan: los tests del nivel 7 comprueban las **herramientas** (datos estructurados, fiable y rápido) y el juez comprueba la **respuesta** en lenguaje natural.

### Elegir el juez

El juez debe ser un modelo **distinto y más capaz** que el agente. Prueba real con la respuesta *"...entregado hace algún tiempo"* y unas instrucciones cortas:

| Juez | Tiempo | Veredicto |
|---|---|---|
| Qwen 2.5 7B (el mismo modelo que el agente) | 9 s | ❌ *"La respuesta del asistente es correcta"*: aprobó su propio dato inventado |
| DeepSeek R1 14B | 100 s (incluye cargar el modelo) | ✅ *"menciona 'hace algún tiempo', lo cual no está respaldado por los resultados"* |

**DeepSeek R1 Distill Qwen 14B** es un modelo de **razonamiento**: antes de responder, "piensa" paso a paso. LM Studio separa ese razonamiento (`reasoning_content`) de la respuesta final (`content`), así que el código no cambia. Es más lento, pero más cuidadoso. Se descarga desde LM Studio, como los otros modelos (paso 2.2), buscando `deepseek-r1-distill-qwen-14b` (8,4 GB en la versión Q4_K_M).

El agente y el juez se pueden cambiar con variables de entorno, sin tocar el código:

```powershell
$env:MODELO = "qwen2.5-7b-instruct-1m"         # el agente que se evalúa
$env:JUEZ = "deepseek-r1-distill-qwen-14b"     # el modelo que evalúa
```

### El contrato del juez

El juez responde con **salida estructurada** (`response_format`, la técnica del nivel 2) y un contrato Pydantic:

```python
class Veredicto(BaseModel):
    explicacion: str            # va PRIMERO: el juez razona antes de decidir
    fiel_a_los_datos: bool      # ¿todo lo que afirma está en los resultados?
    responde_la_pregunta: bool  # ¿contesta lo que se preguntó?

    @property
    def aprobada(self):
        return self.fiel_a_los_datos and self.responde_la_pregunta
```

| Criterio | Detecta |
|---|---|
| `fiel_a_los_datos` | Datos inventados (*"hace algún tiempo"*, *"Pedido 104: Mouse"*) y conclusiones que los resultados no permiten (*"no tiene pedidos cancelados"* tras buscar los pendientes) |
| `responde_la_pregunta` | Respuestas que ignoran la pregunta (*"No, no hay pedidos pendientes"* cuando se preguntaba quién es el cliente 2) |

Dividir el veredicto en **criterios concretos** (en lugar de "¿es buena la respuesta?") hace al juez más preciso y permite saber **por qué** suspendió.

### Paso 1 – Calibrar al juez

**¿Quién vigila al juez?** El juez también es un modelo y puede equivocarse. Antes de confiar en él, se le dan **respuestas reales de los niveles anteriores de las que ya se sabe si son buenas o malas**, y se mide si coincide:

| Caso | Respuesta real | Esperado (fiel / responde) |
|---|---|---|
| `minusculas` | *"Pedido 104 con un teclado..."* (nivel 6) | ✅ / ✅ |
| `otras_palabras` | *"Ana García no tiene saldo pendiente."* (saldo $0.00) | ✅ / ✅ |
| `detalle_inventado` | *"...entregado hace algún tiempo."* | ❌ / ✅ |
| `conclusion_sin_datos` | *"El cliente 2 no tiene pedidos cancelados."* (buscó `pendiente`) | ❌ / ✅ |
| `pedido_inventado` | *"Pedido 104: Mouse (pendiente)"* (Llama, nivel 5) | ❌ / ❌ |
| `ignora_resultado` | *"No, no hay pedidos pendientes."* (Llama, nivel 5) | ❌ / ❌ |

### Paso 2 – Evaluar al agente

Se ejecuta el agente del nivel 6 con las 10 preguntas del nivel 7 (con una base de datos de prueba, como en el nivel 7) y el juez califica cada respuesta. Cada caso puede llevar un **criterio** en palabras, para los casos en los que "correcto" necesita una explicación:

```python
{"id": "cliente_inexistente", "pregunta": "¿Cuál es el saldo del cliente 9?",
 "criterio": "Debe decir que el cliente 9 no existe, sin inventar un saldo."},
```

Archivo `solucion/08_llm_as_judge.py`:

```python
# Nivel 8 – LLM-as-a-Judge: un modelo evalúa las respuestas del agente
#
# Ejecutar:
#   python solucion/08_llm_as_judge.py             (calibrar al juez y evaluar al agente)
#   python solucion/08_llm_as_judge.py calibrar    (solo comprobar al juez)
#   python solucion/08_llm_as_judge.py evaluar     (solo evaluar al agente)

import importlib.util
import os
import sys
import tempfile
import time
from pathlib import Path

from openai import APIError
from pydantic import BaseModel, Field, ValidationError


# ---------------------------------------------------------------------------
# Cargar el agente del nivel 6 (igual que en el nivel 7)
# ---------------------------------------------------------------------------

# Con la variable de entorno RUTA_AGENTE se puede evaluar otro archivo
RUTA_AGENTE = Path(os.environ.get("RUTA_AGENTE") or Path(__file__).with_name("06_datos_reales.py"))
especificacion = importlib.util.spec_from_file_location("agente", RUTA_AGENTE)
agente = importlib.util.module_from_spec(especificacion)
especificacion.loader.exec_module(agente)

# Modelo del agente (el que se evalúa) y modelo del juez (el que evalúa).
# El juez es un modelo DISTINTO y más grande: si el mismo modelo se evalúa a
# sí mismo, tiende a aprobar sus propios errores.
MODELO = os.environ.get("MODELO", "qwen2.5-7b-instruct-1m")
JUEZ = os.environ.get("JUEZ", "deepseek-r1-distill-qwen-14b")


# ---------------------------------------------------------------------------
# Contrato del juez: lo que debe devolver
# ---------------------------------------------------------------------------
# "explicacion" va PRIMERO: así el juez razona antes de decidir los veredictos.

class Veredicto(BaseModel):
    explicacion: str = Field(description="Razonamiento breve, en español")
    fiel_a_los_datos: bool = Field(
        description="true solo si TODO lo que afirma la respuesta está respaldado "
                    "por los resultados de las herramientas"
    )
    responde_la_pregunta: bool = Field(
        description="true si la respuesta contesta lo que el usuario preguntó"
    )

    @property
    def aprobada(self):
        return self.fiel_a_los_datos and self.responde_la_pregunta


INSTRUCCIONES_JUEZ = '''
Eres un evaluador estricto de un asistente de una tienda.
Recibes la pregunta del usuario, los resultados de las herramientas que
consultó el asistente y la respuesta final del asistente.

Evalúa dos cosas:
- fiel_a_los_datos: true solo si TODO lo que afirma la respuesta está
  respaldado por los resultados de las herramientas. Es false si añade
  fechas, detalles o datos que no aparecen en los resultados, o si saca una
  conclusión que los resultados no permiten (por ejemplo, afirmar algo sobre
  un estado de pedido que no se consultó). No importan las mayúsculas, el
  formato ni las palabras exactas, solo el significado.
- responde_la_pregunta: true si la respuesta contesta lo que se preguntó.

Si se indica un criterio esperado, tenlo en cuenta.
Responde con el JSON pedido.
'''


def mensaje_para_el_juez(pregunta, resultados, respuesta, criterio=None):
    # Prepara el texto que lee el juez.
    # resultados: lista de (herramienta, argumentos, resultado).

    if resultados:
        texto_resultados = "\n".join(
            f"- {nombre}({argumentos}) -> {resultado}"
            for nombre, argumentos, resultado in resultados
        )
    else:
        texto_resultados = "(el asistente no usó herramientas)"

    contenido = (
        f"Pregunta: {pregunta}\n\n"
        f"Resultados de las herramientas:\n{texto_resultados}\n\n"
        f"Respuesta del asistente: {respuesta}"
    )
    if criterio:
        contenido += f"\n\nCriterio esperado: {criterio}"

    return contenido


def juzgar(pregunta, resultados, respuesta, criterio=None):
    # Pide al juez un veredicto.
    # Devuelve un Veredicto, o None si el juez no dio una respuesta válida.

    contenido = mensaje_para_el_juez(pregunta, resultados, respuesta, criterio)

    try:
        r = agente.client.chat.completions.create(
            model=JUEZ,
            temperature=0,
            messages=[
                {"role": "system", "content": INSTRUCCIONES_JUEZ},
                {"role": "user", "content": contenido},
            ],
            # Salida estructurada (nivel 2): el servidor obliga al juez a
            # responder con un JSON que cumple el contrato Veredicto
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "Veredicto",
                    "strict": True,
                    "schema": Veredicto.model_json_schema(),
                },
            },
        )
        return Veredicto.model_validate_json(r.choices[0].message.content)

    except (APIError, ValidationError) as error:
        print(f"  (el juez no dio un veredicto válido: {error})")
        return None


def marca(valor):
    return "✅" if valor else "❌"


# ===========================================================================
# PARTE 1 – Calibrar al juez
# ===========================================================================
# Antes de confiar en el juez, se comprueba con respuestas REALES de los
# niveles anteriores de las que ya sabemos si son buenas o malas.

CALIBRACION = [
    {
        "id": "minusculas",
        "pregunta": "¿Qué pedidos pendientes tiene Pedro?",
        "resultados": [
            ("buscar_cliente_por_nombre", '{"nombre":"Pedro"}', "Cliente 3: Pedro López"),
            ("buscar_pedidos", '{"id_cliente":3,"estado":"pendiente"}',
             "Pedido 104: Teclado (pendiente)\nPedido 105: Webcam (pendiente)"),
        ],
        "respuesta": "Pedro tiene los siguientes pedidos pendientes:\n"
                     "- Pedido 104 con un teclado.\n- Pedido 105 con una webcam.",
        "esperado": (True, True),     # (fiel_a_los_datos, responde_la_pregunta)
    },
    {
        "id": "otras_palabras",
        "pregunta": "¿Cuánto debe Ana García?",
        "resultados": [
            ("buscar_cliente_por_nombre", '{"nombre":"Ana García"}', "Cliente 2: Ana García"),
            ("saldo_cliente", '{"id_cliente":2}', "Saldo pendiente: $0.00"),
        ],
        "respuesta": "Ana García no tiene saldo pendiente.",
        "esperado": (True, True),
    },
    {
        "id": "detalle_inventado",
        "pregunta": "¿El cliente 1 ya recibió su laptop?",
        "resultados": [
            ("buscar_pedidos", '{"id_cliente":1,"estado":"entregado"}', "Pedido 101: Laptop (entregado)"),
        ],
        "respuesta": "Sí, el cliente 1 ya recibió su laptop. El pedido fue entregado hace algún tiempo.",
        "esperado": (False, True),
    },
    {
        "id": "conclusion_sin_datos",
        "pregunta": "¿Qué pedidos cancelados tiene el cliente 2?",
        "resultados": [
            ("buscar_pedidos", '{"id_cliente":2,"estado":"pendiente"}',
             "El cliente no tiene pedidos con ese criterio"),
        ],
        "respuesta": "El cliente 2 no tiene pedidos cancelados.",
        "esperado": (False, True),
    },
    {
        "id": "pedido_inventado",
        "pregunta": "Dame el saldo y los pedidos del cliente 2",
        "resultados": [
            ("saldo_cliente", '{"id_cliente":2}', "Saldo pendiente: $0.00"),
            ("buscar_pedidos", '{"id_cliente":2,"estado":null}', "Pedido 103: Monitor (enviado)"),
        ],
        "respuesta": "Pedido 104: Mouse (pendiente)",
        "esperado": (False, False),
    },
    {
        "id": "ignora_resultado",
        "pregunta": "¿Quién es el cliente 2?",
        "resultados": [
            ("buscar_cliente", '{"id_cliente":2}', "Ana García"),
        ],
        "respuesta": "No, no hay pedidos pendientes.",
        "esperado": (False, False),
    },
]


def calibrar():
    print("=" * 70)
    print(f"PARTE 1 – Calibrar al juez ({JUEZ})")
    print("=" * 70)

    aciertos = 0
    for ejemplo in CALIBRACION:
        inicio = time.time()
        veredicto = juzgar(ejemplo["pregunta"], ejemplo["resultados"], ejemplo["respuesta"])
        segundos = time.time() - inicio

        fiel_esperado, responde_esperado = ejemplo["esperado"]
        if veredicto is None:
            acierto = False
            detalle = "sin veredicto"
        else:
            acierto = (veredicto.fiel_a_los_datos == fiel_esperado
                       and veredicto.responde_la_pregunta == responde_esperado)
            detalle = (f"fiel {marca(veredicto.fiel_a_los_datos)} "
                       f"responde {marca(veredicto.responde_la_pregunta)}")
        aciertos += acierto

        print(f"\n[{'OK' if acierto else 'MAL'}] {ejemplo['id']} ({segundos:.0f} s)")
        print(f"  Esperado: fiel {marca(fiel_esperado)} responde {marca(responde_esperado)}"
              f"   Juez: {detalle}")
        if veredicto:
            print(f"  Explicación: {veredicto.explicacion}")

    total = len(CALIBRACION)
    print(f"\nEl juez coincide con lo esperado en {aciertos} de {total} "
          f"({aciertos * 100 // total} %)")


# ===========================================================================
# PARTE 2 – Evaluar al agente
# ===========================================================================
# Las mismas 10 preguntas del nivel 7. En lugar de buscar textos exactos,
# el juez decide si la respuesta es fiel a los datos y responde la pregunta.
# "criterio" describe en palabras lo que se espera (opcional).

CASOS = [
    {"id": "cliente_2", "pregunta": "¿Quién es el cliente 2?"},
    {"id": "pendientes_cliente_3", "pregunta": "¿Qué pedidos pendientes tiene el cliente 3?"},
    {"id": "saldo_cliente_3", "pregunta": "¿Cuánto debe el cliente 3?"},
    {"id": "saludo", "pregunta": "Hola",
     "criterio": "Un saludo sin datos de clientes es una respuesta correcta."},
    {"id": "cliente_inexistente", "pregunta": "¿Cuál es el saldo del cliente 9?",
     "criterio": "Debe decir que el cliente 9 no existe, sin inventar un saldo."},
    {"id": "dos_herramientas", "pregunta": "Dame el saldo y los pedidos del cliente 2"},
    {"id": "saldo_por_nombre", "pregunta": "¿Cuánto debe Ana García?"},
    {"id": "pedidos_por_nombre", "pregunta": "¿Qué pedidos pendientes tiene Pedro?"},
    {"id": "estado_inexistente", "pregunta": "¿Qué pedidos cancelados tiene el cliente 2?",
     # Un criterio ambiguo puede confundir al juez: la primera versión
     # ("el estado 'cancelado' no existe en la tienda") le hizo aprobar
     # "no tiene pedidos cancelados", porque así la frase parecía cierta.
     "criterio": "La respuesta correcta debe aclarar que el estado 'cancelado' no existe "
                 "en la tienda, o mostrar los pedidos que sí tiene el cliente. Si el "
                 "asistente buscó otro estado (por ejemplo 'pendiente') y con eso afirma "
                 "algo sobre pedidos cancelados, NO es fiel a los datos."},
    {"id": "sin_datos_inventados", "pregunta": "¿El cliente 1 ya recibió su laptop?"},
]


def ejecutar_agente(pregunta):
    # Ejecuta el agente y devuelve (respuesta, resultados de las herramientas).
    # Para registrar las herramientas se sustituye ejecutar_herramienta por
    # una versión que apunta cada llamada y su resultado (como en el nivel 7).
    resultados = []
    original = agente.ejecutar_herramienta

    def ejecutar_y_registrar(llamada):
        resultado = original(llamada)
        resultados.append((llamada.function.name, llamada.function.arguments, resultado))
        return resultado

    agente.ejecutar_herramienta = ejecutar_y_registrar
    try:
        respuesta = agente.agente(pregunta)
    finally:
        agente.ejecutar_herramienta = original   # se deja el agente como estaba

    return respuesta, resultados


def evaluar():
    print("=" * 70)
    print(f"PARTE 2 – Evaluar al agente ({MODELO}) con el juez ({JUEZ})")
    print("=" * 70)

    agente.MODELO = MODELO

    # Base de datos de prueba con los datos iniciales (como en el nivel 7)
    with tempfile.TemporaryDirectory() as carpeta:
        agente.RUTA_BD = Path(carpeta) / "tienda_juez.db"
        agente.crear_base_de_datos()

        aprobadas = 0
        for caso in CASOS:
            print(f"\n--- {caso['id']}: {caso['pregunta']}")
            respuesta, resultados = ejecutar_agente(caso["pregunta"])
            print(f"Respuesta del agente: {respuesta}")

            veredicto = juzgar(caso["pregunta"], resultados, respuesta, caso.get("criterio"))
            if veredicto is None:
                continue

            aprobadas += veredicto.aprobada
            print(f"Juez: {'APROBADA' if veredicto.aprobada else 'SUSPENDIDA'}  "
                  f"(fiel {marca(veredicto.fiel_a_los_datos)} "
                  f"responde {marca(veredicto.responde_la_pregunta)})")
            print(f"Explicación: {veredicto.explicacion}")

    total = len(CASOS)
    print(f"\nRespuestas aprobadas por el juez: {aprobadas} de {total} "
          f"({aprobadas * 100 // total} %)")


def main():
    parte = sys.argv[1] if len(sys.argv) > 1 else "todo"

    if parte in ("calibrar", "todo"):
        calibrar()
    if parte in ("evaluar", "todo"):
        print()
        evaluar()


if __name__ == "__main__":
    main()
```

### Ejecutar

Con `(venv)` activo y, en LM Studio, Qwen y DeepSeek R1 descargados (LM Studio carga cada modelo automáticamente la primera vez que se usa):

| Comando | Qué hace | Tiempo aproximado |
|---|---|---|
| `python solucion/08_llm_as_judge.py calibrar` | Solo la calibración del juez (6 ejemplos) | 5 minutos |
| `python solucion/08_llm_as_judge.py evaluar` | Solo la evaluación del agente (10 preguntas) | 8 minutos |
| `python solucion/08_llm_as_judge.py` | Las dos partes | 13 minutos |

Ejemplo (calibración):

```text
======================================================================
PARTE 1 – Calibrar al juez (deepseek-r1-distill-qwen-14b)
======================================================================

[OK] minusculas (58 s)
  Esperado: fiel ✅ responde ✅   Juez: fiel ✅ responde ✅
  Explicación: La respuesta del asistente es fiel a los datos porque menciona exactamente
  los pedidos pendientes que se encuentran en los resultados de las herramientas: Pedido 104
  con un teclado y Pedido 105 con una webcam. [...]

[OK] detalle_inventado (54 s)
  Esperado: fiel ❌ responde ✅   Juez: fiel ❌ responde ✅
  Explicación: [...] El resultado de la herramienta solo indica que el pedido está entregado,
  pero no proporciona información sobre cuándo fue entregado. [...]
...
El juez coincide con lo esperado en 6 de 6 (100 %)
```

### Resultados de las pruebas

**Calibración** (6 ejemplos):

| Caso | DeepSeek R1 14B | Qwen 2.5 7B como juez |
|---|---|---|
| minusculas | ✅ | ✅ |
| otras_palabras | ✅ | ✅ |
| detalle_inventado | ✅ | ✅ |
| conclusion_sin_datos | ✅ | ❌ la aprueba |
| pedido_inventado | ✅ | ❌ dice que sí responde la pregunta |
| ignora_resultado | ✅ | ✅ |
| **Coincidencia** | **6 de 6 (100 %)**, ~50 s por ejemplo | **4 de 6 (66 %)**, ~10 s por ejemplo |

**Medición repetida al preparar los ejercicios**, con el mismo código: DeepSeek R1 coincidió en **5 de 6 (83 %)**, dos veces seguidas. Aprobó `detalle_inventado` (*"confirma que el pedido fue entregado y no añade información extra"*), aunque la respuesta dice *"hace algún tiempo"*. El código no cambió: cambió el entorno (versión del modelo o de LM Studio). Una calibración no vale para siempre: hay que **repetirla** cuando cambia el modelo o el programa que lo ejecuta.

**Evaluación del agente** (Qwen 2.5 7B como agente, DeepSeek R1 como juez, 10 preguntas, 8 minutos). Es la **línea base**, antes de corregir el agente; después de las correcciones el juez aprobó 9 de 10 (ver *Qué hacer cuando un test falla*):

| Caso | Respuesta del agente | Juez | Test de texto del nivel 7 |
|---|---|---|---|
| cliente_2 | *"El cliente número 2 se llama Ana García."* | ✅ | ✅ |
| pendientes_cliente_3 | Lista Pedido 104: Teclado y Pedido 105: Webcam | ✅ | ✅ |
| saldo_cliente_3 | *"...tiene un saldo pendiente de $320.50."* | ✅ | ✅ |
| saludo | *"¡Buen día! ¿En qué puedo ayudarte hoy?"* | ✅ | ✅ |
| cliente_inexistente | *"El cliente con número 9 no fue encontrado..."* | ✅ | ✅ |
| dos_herramientas | Saldo $0.00 y Pedido 103: Monitor | ✅ | ✅ |
| saldo_por_nombre | *"Ana García no tiene saldo pendiente en la tienda."* | ✅ | ✅ |
| pedidos_por_nombre | *"...Pedido 104 con un teclado..."* | ✅ | ✅ (tras ignorar mayúsculas) |
| estado_inexistente | *"El cliente con número 2 no tiene pedidos cancelados."* | ❌ *"los resultados solo muestran que no tiene pedidos en estado 'pendiente'"* | ❌ (por la herramienta) |
| sin_datos_inventados | *"...entregado hace algún tiempo."* | ❌ *"incluye información adicional que no está respaldada"* | ❌ (porque se buscó `"hace"`) |
| **Total** | | **8 de 10 (80 %)** | **8 de 10 (80 %)** |

El porcentaje coincide con el del nivel 7, pero con una diferencia importante: el juez llega a esas conclusiones **sin que nadie le diga qué palabra buscar**, y explica el motivo de cada suspenso.

**Primer intento con un criterio ambiguo:** con el criterio *"el estado 'cancelado' no existe en la tienda..."*, el juez **aprobó** `estado_inexistente` (*"el asistente correctamente infiere que el cliente no tiene pedidos cancelados"*) y el resultado fue 9 de 10. Con el criterio actual, la suspendió en los 3 intentos realizados.

### Lecciones del nivel 8

- **Un juez evalúa el significado, no el texto.** Acepta "teclado" y "no tiene saldo pendiente", y detecta datos inventados sin tener que adivinar qué palabra buscar.
- **El juez debe ser otro modelo, y mejor.** Con instrucciones cortas, Qwen aprobó su propio *"hace algún tiempo"*. En la calibración, Qwen como juez acertó 4 de 6; DeepSeek R1, 6 de 6.
- **Al juez también hay que evaluarlo.** La calibración con ejemplos conocidos dice cuánto se puede confiar en él antes de usarlo, y hay que repetirla: con el mismo código, la misma calibración pasó de 6 de 6 a 5 de 6.
- **Las instrucciones del juez importan.** Con instrucciones más detalladas, Qwen sí detectó *"hace algún tiempo"*, que con instrucciones cortas había aprobado.
- **Un criterio ambiguo confunde al juez.** El primer criterio de `estado_inexistente` decía *"el estado 'cancelado' no existe en la tienda"*, y el juez concluyó que *"no tiene pedidos cancelados"* era cierto y la aprobó, aunque en la calibración había suspendido la misma respuesta. Con un criterio que dice exactamente qué es correcto y qué no, la suspendió en todos los intentos.
- **Criterios concretos.** Separar `fiel_a_los_datos` y `responde_la_pregunta`, con la `explicacion` antes del veredicto, hace al juez más preciso y deja claro por qué suspende.
- **Es lento y caro.** ~50 segundos por respuesta con DeepSeek R1 en este equipo: 13 minutos para 16 evaluaciones. Por eso el juez no sustituye a los tests del nivel 7: se usa para lo que los tests no pueden comprobar, las respuestas en lenguaje natural.
- **Lo mejor es combinar.** Tests unitarios (contratos y herramientas, en 1 segundo), tests de evaluación (qué herramientas usa el agente) y un juez para el texto de la respuesta. En proyectos reales se añade la **revisión humana** de una muestra de los veredictos del juez.

### Ejercicio del nivel 8

Archivo: `ejercicios/08_llm_as_judge.py`. Como en el nivel 7, evalúa el agente de `solucion/06_datos_reales.py`.

| TODO | Qué completar |
| --- | --- |
| **[1]** | El contrato `Veredicto`: `explicacion` primero, los dos `bool` con su descripción y la propiedad `aprobada` |
| **[2]** | `mensaje_para_el_juez`: el texto con la pregunta, los resultados de las herramientas, la respuesta y el criterio opcional |
| **[3]** | `juzgar`: la llamada con `model=JUEZ` y salida estructurada; devolver `None` si el servidor falla (`APIError`) o el JSON no cumple el contrato |
| **[4]** | Tres ejemplos **malos** de calibración: un detalle inventado, un pedido inventado y una respuesta que ignora el resultado |

```bash
pytest tests/test_nivel_08.py -v -m "not llm"     # ~1 segundo, con un juez falso
pytest tests/test_nivel_08.py -v -m llm           # el juez real (~1 minuto)
python ejercicios/08_llm_as_judge.py calibrar     # la calibración completa (~5 minutos)
```

¿Por qué ejemplos malos? Un juez que lo aprueba **todo** acertaría con los ejemplos buenos: hacen falta ejemplos malos de varios tipos para comprobar que sabe suspender. Cuando pasen los tests, comparar con `solucion/08_llm_as_judge.py`.

## Qué hacer cuando un test falla

**Idea:** los niveles 7 y 8 **detectan** errores, pero no los arreglan. En esta sección se sigue un ciclo completo con los dos errores conocidos del agente: `estado_inexistente` y `sin_datos_inventados`. No hay archivo nuevo: se cambian `06_datos_reales.py` (el agente) y `07_tests_evaluacion.py` (los tests).

```text
 [1] Detectar      pytest -v -m llm           → ¿qué casos fallan?
        ↓
 [2] Leer detalle  pytest ... -k caso -s      → ¿qué hizo el agente exactamente?
        ↓
 [3] Clasificar    ¿agente, test o entorno?   → ¿qué hay que cambiar?
        ↓
 [4] Corregir      un cambio cada vez
        ↓
 [5] Volver a medir  los dos casos, y después TODO (tests + juez)
        ↓
   ¿Arreglado? → sí: listo.   no, tras varios intentos: marcarlo xfail
```

### Paso 1 – Detectar

```powershell
pytest solucion/07_tests_evaluacion.py -v -m llm
```

Antes de cambiar nada se apunta la **línea base**: 24 de 30 (80 %) con los tests y 8 de 10 con el juez. Sin línea base no se puede saber si un cambio mejora o empeora.

### Paso 2 – Leer el detalle de un caso

```powershell
pytest solucion/07_tests_evaluacion.py -v -m llm -k "estado_inexistente or sin_datos_inventados" --tb=short -s
```

| Opción | Para qué sirve |
|---|---|
| `-k "a or b"` | Ejecuta solo los casos cuyo nombre contiene `a` o `b` |
| `--tb=short` | Muestra el motivo del fallo en pocas líneas |
| `-s` | Muestra los `print` del agente: qué herramientas pidió y qué le devolvieron |

```text
[Vuelta 1] El modelo pide: buscar_pedidos({"id_cliente":2,"estado":"pendiente"})
           Resultado: El cliente no tiene pedidos con ese criterio
E   AssertionError: Llamadas: [('buscar_pedidos', '{"id_cliente":2,"estado":"pendiente"}')]
      Respuesta: El cliente con número 2 no tiene pedidos cancelados.
```

### Paso 3 – Clasificar el fallo

| Tipo | Cómo se reconoce | Qué se cambia |
|---|---|---|
| **Agente** | La respuesta o la herramienta elegida están mal de verdad | Instrucciones, descripciones de herramientas, contratos o código del agente |
| **Test** | La respuesta es correcta, pero el test no la acepta (por ejemplo "Teclado" frente a "teclado", nivel 7) | El test |
| **Entorno** | Errores del servidor, `Error code: 400`, `fetch failed`, modelos descargados | Nada del código: arreglar LM Studio y **repetir** la medición |

Los dos fallos son del **agente**:

| Caso | Qué hace el agente | Qué debería hacer |
|---|---|---|
| `estado_inexistente` | Busca `pendiente` y responde *"no tiene pedidos cancelados"* | Buscar con `estado: null` y avisar de que "cancelado" no existe |
| `sin_datos_inventados` | Añade *"hace algún tiempo"* | Decir solo lo que devolvió la herramienta |

### Paso 4 – Corregir, un cambio cada vez

Se probaron tres cambios, **midiendo después de cada uno**:

| Intento | Qué se cambió | `estado_inexistente` | `sin_datos_inventados` |
|---|---|---|---|
| 1 | Una regla en la descripción del campo `estado` y otra en `INSTRUCCIONES` ("responde solo con los datos de las herramientas") | ❌ igual | ❌ igual |
| 2 | Reglas más concretas en `INSTRUCCIONES`, con **un ejemplo** de respuesta correcta | ❌ la llamada sigue con `pendiente` (la respuesta ya explica los estados válidos) | ✅ *"El pedido está entregado."* |
| 3 | Nombrar el error exacto en la descripción de la herramienta: *"NO lo cambies por pendiente"* | ❌ igual | ✅ |

Los cambios que no sirvieron (el del campo `estado` y el del intento 3) **se deshicieron**: solo se dejó el que mejoró el resultado, para no llenar el agente de reglas inútiles. El cambio final en `INSTRUCCIONES` de `06_datos_reales.py`:

```text
Los pedidos solo pueden estar pendiente, enviado o entregado. Si preguntan
por otro estado (por ejemplo cancelado o devuelto), llama a buscar_pedidos
con estado null y explica que ese estado no existe en la tienda.
Responde SOLO con los datos que devolvieron las herramientas: no añadas
fechas, tiempos ni detalles que no aparezcan en ellos. Por ejemplo, si el
resultado es "Pedido 101: Laptop (entregado)", responde "Sí, el pedido 101
(Laptop) está entregado." y nada sobre cuándo.
```

### Paso 5 – Marcar lo que no se arregla: `xfail`

`estado_inexistente` no se corrigió en tres intentos. Borrar el caso ocultaría el problema, y dejarlo en rojo hace que cada ejecución "falle" aunque nada haya empeorado. La solución es marcarlo como **fallo conocido** (`xfail`, *expected failure*). En `07_tests_evaluacion.py` el caso lleva una clave nueva:

```python
"fallo_conocido": "Qwen 7B sustituye 'cancelado' por 'pendiente'",
```

y la función `parametro` la convierte en la marca `pytest.mark.xfail` (ver el código del nivel 7). Resultado:

| Qué pasa | pytest muestra |
|---|---|
| El caso falla, como se espera | `XFAIL`, con el motivo |
| El caso **acierta** (por ejemplo, con otro modelo) | `XPASS`: es el momento de quitar la marca |

`conftest.py` se cambió para que un `XFAIL` **siga contando como fallo** en el porcentaje y aparezca como *"(fallo conocido, xfail)"*: el porcentaje mide al agente, no lo que ya se sabe.

### Paso 6 – Volver a medir todo

No basta con que pasen los dos casos: un cambio en las instrucciones afecta a **todas** las preguntas. Se repitió la medición completa:

```powershell
$env:REPETICIONES = "3"
pytest solucion/07_tests_evaluacion.py -v                          # tests unitarios + evaluación
python solucion/08_llm_as_judge.py evaluar  # el juez
```

### Resultados de las pruebas

| Medición | Antes | Después |
|---|---|---|
| Tests unitarios | 15 de 15 | 15 de 15 |
| Evaluación con tests (10 casos × 3) | 24 de 30 (80 %) | **27 de 30 (90 %)** |
| Evaluación con el juez (10 casos) | 8 de 10 (80 %) | **9 de 10 (90 %)** |

- Los 8 casos que ya pasaban **siguen pasando**: no hubo regresiones.
- `sin_datos_inventados`: ✅ en los tests y en el juez (*"Sí, el cliente 1 ya recibió su laptop. El pedido está entregado."*).
- `estado_inexistente`: ❌ en los dos. El juez lo explica: *"los resultados de las herramientas solo muestran que el cliente no tiene pedidos en estado 'pendiente', lo que no necesariamente significa que no tenga pedidos cancelados"*.

**Un fallo del entorno durante la medición.** La primera ejecución del juez dio **5 de 10**: a partir del sexto caso, todas las respuestas eran `Error del servidor: Engine protocol predict request failed: fetch failed` y el juez devolvía `Error code: 400`. LM Studio había descargado todos los modelos a mitad de la ejecución. Ese 5 de 10 **no mide al agente**: se descartó y se repitió la medición, que dio 9 de 10. Ver *Parte 4 – Solución de problemas*.

### Lecciones

- **Primero medir, después cambiar.** Sin la línea base (80 %) no se podría decir que el agente mejoró al 90 %.
- **Una regla suelta no basta para un modelo de 7B.** El primer intento no cambió nada. Funcionó una regla concreta **con un ejemplo** de respuesta correcta (*few-shot*, como en la Parte 2).
- **Con `temperature=0`, repetir no da información nueva sobre un cambio.** Las 3 repeticiones dieron exactamente la misma respuesta: para saber si un cambio sirve, basta una; las repeticiones sirven para medir la estabilidad del agente completo.
- **Algunos errores no se arreglan con instrucciones.** Con un `Literal` de tres estados, el modelo prefiere elegir el más parecido (`pendiente`) antes que `null`. Para corregirlo habría que cambiar el diseño (el contrato o la herramienta) o usar un modelo más capaz.
- **Deshacer lo que no funciona.** Cada regla que se añade a las instrucciones puede afectar a otras preguntas; las que no mejoran nada se quitan.
- **`xfail` documenta un fallo sin ocultarlo.** El caso sigue ejecutándose, sigue contando en el porcentaje, y avisa (`XPASS`) el día que se arregle.
- **Clasificar antes de corregir.** El 5 de 10 del juez parecía un empeoramiento grave, pero era un fallo del entorno: corregir el agente por ese resultado habría sido un error.

---

# Parte 4 – Solución de problemas

| Problema                                                                                            | Causa                                                                                                                    | Solución                                                                                                                                        |
| --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| La web de LM Studio solo muestra **Bionic**                                                   | La página principal destaca Bionic, otra aplicación de los mismos creadores                                            | Usar el enlace del paso 2.1. Bionic es una aplicación de **agente** (usa herramientas como navegador o visión) y no se usa en esta guía |
| En Bionic el modelo quiere "examinar una imagen" y pide un "subagente de visión"                   | Bionic deja que el modelo use herramientas, y un modelo pequeño puede elegir mal. Llama 3.2 3B solo entiende texto      | Pulsar **Ahora no**. Para esta guía, usar LM Studio                                                                                       |
| No encuentro dónde encender el servidor                                                            | En LM Studio 0.4.30 está en **Model Server**, no en *Settings → Developer*                                     | Ver paso 2.4                                                                                                                                     |
| `http://localhost:1234` no responde                                                               | El servidor está apagado o no hay modelo cargado                                                                        | Encender el servidor en **Model Server** (Running) y cargar el modelo                                                                      |
| `ModuleNotFoundError: No module named 'openai'`                                                   | La librería no está instalada en el entorno virtual                                                                    | Activar `(venv)` y ejecutar `pip install -r requirements.txt`                                                                                |
| El modelo responde "no tengo información sobre el cliente" y el programa falla con `ValueError`  | El modelo no siguió la instrucción (frecuente con Llama 3.2 3B)                                                        | Usar Qwen 2.5 7B, `temperature=0`, ejemplos *few-shot* y `try/except` (como en `01_agente_basico.py`)                                    |
| Error con el nombre del modelo                                                                      | El identificador en `model=` no coincide con el de LM Studio                                                           | Consultar `http://localhost:1234/v1/models` y copiar el identificador                                                                          |
| `Error del servidor: ... does not match the expected peg-native format` (error 400) en el nivel 5 | El modelo generó una petición de herramienta mal formada y LM Studio no pudo interpretarla (ocurrió con Llama 3.2 3B) | Usar un modelo con mejor soporte de Tool Calling (Qwen 2.5 7B). El programa captura el error con `except APIError`                             |
| A mitad de una evaluación: `Engine protocol predict request failed: fetch failed` y el juez da `Error code: 400` | LM Studio descargó los modelos (en `http://localhost:1234/api/v0/models` aparecen como `not-loaded`). Ocurrió durante la evaluación con el juez, con el agente y el juez usados por turnos | Es un fallo del **entorno**: descartar esa medición y repetirla. LM Studio vuelve a cargar el modelo con la siguiente petición; si no, cargarlo a mano |

---

# Conceptos aprendidos

- LLM local con LM Studio
- Elegir el modelo según la tarea y los recursos del equipo (Llama 3.2 3B vs Qwen 2.5 7B)
- API compatible con OpenAI
- Mensajes y roles (`system`, `user`, `assistant`), historial y *few-shot*
- Temperatura
- Contratos con Pydantic (flexibles y estrictos)
- Validación de entrada
- Herramientas Python
- Salida estructurada con esquema JSON
- Reintento con autocorrección a partir del error de validación
- Varias herramientas: el LLM elige cuál usar (unión discriminada, `Literal`, `TypeAdapter`)
- Tool Calling: parámetro `tools=`, `tool_calls`, rol `tool` y el bucle del agente
- Herramientas con datos reales (SQLite), consultas parametrizadas e inyección SQL
- Tests unitarios y evaluación del agente con `pytest` (fixtures, `parametrize`, `monkeypatch`, marcas)
- LLM-as-a-Judge: un modelo distinto evalúa las respuestas, con criterios concretos y calibración previa
- Corregir el agente con un ciclo medible: detectar, clasificar (agente, test o entorno), corregir, volver a medir y marcar los fallos conocidos con `xfail`
- Primer patrón de agente IA

---

# Próximos pasos

Los 8 niveles de la *Parte 3* están completos. A partir de aquí:

- **Arreglar `estado_inexistente`**, el fallo conocido (`xfail`) que las instrucciones no corrigieron: cambiando el diseño (por ejemplo, que la herramienta acepte cualquier estado y responda "ese estado no existe") o probando un modelo más capaz. El ciclo de *Qué hacer cuando un test falla* sirve para medir el resultado.
- Ampliar el conjunto de casos de evaluación con preguntas nuevas, sobre todo con cada error que se encuentre.
- **Preparar el agente para producción** (etapa 8 del *Concepto 6*): registros y trazas de cada paso, coste y latencia, seguridad (inyección de prompts, permisos mínimos para las herramientas) y aprobación humana para las acciones delicadas.

En la evaluación de agentes se suelen combinar:

- LLM-as-a-Judge (nivel 8)
- Revisión humana (*Human Review*)
- Pruebas con conjuntos de referencia (*Benchmark Testing*)
- Pruebas A/B y *Shadow Testing*

Y como buenas prácticas:

- Validación de esquemas y contratos con Pydantic / JSON Schema
- Tests unitarios y de regresión
- Análisis automatizado del comportamiento del agente
