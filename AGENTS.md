# AGENTS.md

Instrucciones para asistentes de IA (Claude Code, GitHub Copilot y otros) que trabajen en este repositorio.

## Qué es este proyecto

Material educativo en español: la guía **"HOWTO: Mi primer agente de IA local con Python + Pydantic"** (`How-To-Agente-LLM-Local.md`), convertida en un curso de ejercicios. En nueve niveles (0 a 8) se construye un agente que usa un LLM local servido por **LM Studio** (API compatible con OpenAI en `http://localhost:1234/v1`): contratos con Pydantic, herramientas, salida estructurada, reintentos, Tool Calling, SQLite, tests con pytest y LLM como juez.

El repositorio es una **plantilla de GitHub**: cada alumno crea su propia copia y resuelve los ejercicios en una rama `mi-solucion`.

## Estructura

| Ruta | Contenido |
| --- | --- |
| `How-To-Agente-LLM-Local.md` | La guía, con la sección *Ejercicio del nivel N* al final de cada nivel |
| `Guia-Configurar-LLM-Local.md` | Guía complementaria de parámetros y configuración de LLM locales |
| `README.md` | Portada del repositorio, para el alumno |
| `ejercicios/` | Un archivo por nivel (`00_...py` a `08_...py`) con huecos `TODO [1]`, `TODO [2]`… |
| `solucion/` | Los mismos archivos, resueltos y probados contra LM Studio |
| `tests/` | `test_nivel_XX.py`: verifican los ejercicios; `conftest.py` carga el archivo y simula el modelo (cliente falso) |
| `docs/logos/` | Logos de SNSI (no incluidos en la licencia MIT) |

## Comandos

Desde la raíz del repositorio, con el entorno virtual activado:

```bash
pytest tests/test_nivel_01.py -v               # verificar un nivel del alumno
pytest tests/test_nivel_01.py -v -k todo_1     # solo un TODO
pytest -m "not llm"                            # todo, sin llamar al modelo real
pytest --solucion -m "not llm"                 # los mismos tests contra solucion/: esperado 109 passed
```

- Con los ejercicios sin resolver, `pytest -m "not llm"` da `97 failed, 2 passed, 10 skipped`: es lo esperado.
- Los tests marcados `llm` llaman a LM Studio y se saltan (*skip*) si el servidor no responde.
- En Windows, si la consola muestra mal las tildes: `$env:PYTHONUTF8=1`.
- Los niveles 7 y 8 evalúan el agente de `solucion/06_datos_reales.py`; la variable de entorno `RUTA_AGENTE` permite usar otro.

## Si estás ayudando a un alumno a resolver un ejercicio

- El objetivo es que **el alumno aprenda a construir el agente**. Guíalo con preguntas y pistas (qué pide el comentario del `TODO`, qué concepto de la guía aplica, qué sección leer, qué significa el mensaje del test que falla) en lugar de escribir la solución, salvo que la pida explícitamente.
- **No copies código de `solucion/`** ni lo muestres completo: es la referencia que el alumno usa para comparar al final. Si pide comparar, ayúdalo a interpretar `git diff --no-index ejercicios/<archivo> solucion/<archivo>`.
- Cada `TODO [n]` trae un comentario con lo que hay que hacer y una pista. Se completa sustituyendo `pass` o `raise NotImplementedError(...)` por el código que pide, **sin cambiar los nombres** de clases, funciones y variables, porque los tests los buscan por su nombre.
- No modifiques `tests/` ni `solucion/` para que un ejercicio pase: los tests son el enunciado.
- Los mensajes de los tests empiezan por el número del `TODO` que hay que revisar: úsalos para orientar la pista.
- **Nivel 7:** el alumno escribe los tests. `tests/test_nivel_07.py` los ejecuta contra el agente correcto (deben pasar) y contra 8 copias con errores puestos a propósito (*mutantes*: contra cada una, algún test debe fallar). Si un mutante sobrevive, ayúdalo a descubrir qué comportamiento no está probando, sin nombrar el test que falta.
- Recuérdale ejecutar su código con LM Studio (`python ejercicios/01_agente_basico.py`) además de pasar los tests, y guardar cada TODO resuelto con un commit en su rama `mi-solucion`.

## Si estás manteniendo el curso

- **Los ejercicios son el enunciado:** no completes los `TODO` de `ejercicios/`.
- **El código debe coincidir en tres lugares:** los bloques de código de la guía, `solucion/` y la parte ya resuelta de `ejercicios/`. Si cambias uno, actualiza los otros y verifica que `pytest --solucion -m "not llm"` siga en `109 passed` y que los ejercicios vacíos sigan fallando.
- **Las salidas que muestra la guía deben ser reales:** ejecuta el código contra LM Studio y copia la salida verdadera, también cuando algo falla.
- No uses Ollama en los ejemplos: el proyecto usa solo LM Studio.
- Modelos usados: `qwen2.5-7b-instruct-1m` (agente) y `deepseek-r1-distill-qwen-14b` (juez del nivel 8).

## Estilo

- Todo en **español**: textos, nombres de funciones, variables y tests, comentarios y mensajes de commit.
- Escribe para alguien que programa en Python pero es nuevo en agentes y LLM: frases claras, tablas y ejemplos concretos.
- Pasos con números legibles: `[1]`, `Paso 1`.
- Python 3.10 o superior.
