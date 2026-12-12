<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logos/snsi-horizontal-blanco.png">
    <img src="docs/logos/snsi-horizontal-color.png" alt="SNSI – San Nicolás Servicios de Ingeniería" width="420">
  </picture>
</p>

# Guía Práctica de Configuración LLM Local: parámetros y configuración en Ollama y LM Studio

> Sin pretender profundizar demasiado en los conceptos, a continuación se explican los términos, parámetros y configuraciones que se usan habitualmente para correr modelos de lenguaje en equipos locales.

**Analogía central:** el modelo es **un chef que trabaja en tu cocina (tu PC)**. Algunos términos describen al chef, otros cómo cocina y otros cómo está equipada la cocina.

---

## Índice

1. [Términos del modelo (cómo es el chef)](#1-términos-del-modelo-cómo-es-el-chef)
2. [Parámetros de generación (cómo cocina el chef)](#2-parámetros-de-generación-cómo-cocina-el-chef)
3. [Configuración de hardware y rendimiento (cómo está equipada la cocina)](#3-configuración-de-hardware-y-rendimiento-cómo-está-equipada-la-cocina)
4. [Dónde se configura cada cosa](#4-dónde-se-configura-cada-cosa)
5. [Paso a paso para elegir y configurar un modelo](#5-paso-a-paso-para-elegir-y-configurar-un-modelo)
6. [Resumen](#6-resumen)

---

## 1. Términos del modelo (cómo es el chef)

| Término                                     | Qué significa                                                                                         | Analogía                                                                                                                    |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- |
| **Parámetros (7B, 14B, 70B)**         | Cantidad de "pesos" del modelo, en miles de millones (B = *billion*).                                | Recetas y experiencia que el chef tiene memorizadas. Más parámetros dan un chef más capaz, pero también más pesado.     |
| **Cuantización (Q4_K_M, Q8_0, FP16)** | Cuántos bits usa cada peso. Con menos bits el modelo ocupa menos memoria y pierde algo de precisión. | Como comprimir una foto: FP16 es el RAW, Q8 un JPG de alta calidad y Q4 un JPG comprimido que todavía se ve bien.           |
| **GGUF**                               | Formato de archivo de modelos que usan Ollama y LM Studio (vienen de llama.cpp).                       | El "envase" estándar en que llega el chef.                                                                                  |
| **MLX**                                | Formato optimizado para Mac con chip Apple (solo en LM Studio).                                        | Envase especial para cocinas Apple.                                                                                          |
| **Base vs Instruct/Chat**              | *Base* solo completa texto. *Instruct* está entrenado para seguir órdenes y conversar.           | Un chef sin formación de atención al cliente frente a uno que sabe tomar pedidos. Para uso normal, elige siempre Instruct. |
| **Token**                              | Unidad de texto que procesa el modelo (≈ ¾ de palabra en inglés, algo menos en español).           | Los "ingredientes" que el chef procesa uno a uno.                                                                            |
| **Embeddings**                         | Modelos que convierten texto en vectores numéricos y no generan texto.                                | No es un chef, es un catalogador de despensa. Se usan para RAG y búsqueda semántica.                                       |

### Regla rápida de memoria

```
GB ≈ parámetros (B) × bits ÷ 8   (+ 15–20 % extra)
```

| Modelo | Cuantización | Memoria aproximada |
| ------ | ------------- | ------------------ |
| 7B     | Q4            | 4–5 GB            |
| 14B    | Q4            | 8–9 GB            |
| 7B     | FP16          | 14–15 GB          |

**Recomendación práctica:** **Q4_K_M** es el punto dulce entre calidad y tamaño. Si te sobra memoria, usa **Q5_K_M** o **Q6_K**.

---

## 2. Parámetros de generación (cómo cocina el chef)

Estos parámetros controlan **qué palabra elige el modelo en cada paso**. El modelo calcula probabilidades para miles de tokens posibles y estos ajustes deciden cómo escoge entre ellos.

| Parámetro                         | Qué hace                                                                                                                   | Analogía                                                               | Valores típicos                                              |
| ---------------------------------- | --------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- | ------------------------------------------------------------- |
| **temperature**              | Controla la aleatoriedad. Con 0 el modelo es casi determinista; con >1 se vuelve creativo y a veces dice cosas sin sentido. | La "perilla de improvisación" del chef.                                | Código/SQL: 0.1–0.3 · Chat: 0.6–0.8 · Creativo: 0.9–1.1 |
| **top_k**                    | Solo considera las K palabras más probables.                                                                               | El chef elige solo entre los 40 ingredientes más adecuados.            | 20–40                                                        |
| **top_p** (nucleus)          | Considera las palabras más probables hasta sumar un P % de probabilidad.                                                   | Elige entre los ingredientes que juntos cubren el 90 % de lo razonable. | 0.8–0.95                                                     |
| **min_p**                    | Descarta palabras con probabilidad menor a un % de la mejor opción. Es una alternativa moderna a top_p.                    | Descarta ingredientes que el chef considera "muy improbables".          | 0.05–0.1                                                     |
| **repeat_penalty**           | Castiga repetir tokens recientes.                                                                                           | Evita que el chef ponga sal cinco veces.                                | 1.05–1.15 (con valores altos el texto sale raro)             |
| **seed**                     | Semilla aleatoria. Con la misma semilla y el mismo prompt obtienes la misma respuesta.                                      | Repetir exactamente el mismo plato.                                     | Útil para pruebas reproducibles                              |
| **num_predict / max tokens** | Máximo de tokens a generar.                                                                                                | Tamaño máximo del plato.                                              | -1 = sin límite                                              |
| **stop**                     | Secuencias que detienen la generación.                                                                                     | La campana de "¡plato listo!".                                         | Ej.: `"\n\n"`, `"</sql>"`                                 |

> 💡 **Consejo:** ajusta **una sola perilla a la vez**. La que más impacto tiene es *temperature*. Lo normal es dejar top_k/top_p en sus valores por defecto y mover solo esa.

---

## 3. Configuración de hardware y rendimiento (cómo está equipada la cocina)

| Configuración                               | Qué significa                                                                      | Analogía                                                                                                                      |
| -------------------------------------------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| **Context length (num_ctx)**           | Cuántos tokens "recuerda" a la vez: tu prompt, el historial y la respuesta.        | El tamaño del mesón de trabajo. Si es chico, el chef olvida lo del principio de la conversación.                            |
| **KV cache**                           | Memoria que guarda el contexto ya procesado. **Crece con el context length.** | Los apuntes del chef sobre el mesón.                                                                                          |
| **GPU offload (num_gpu)**              | Cuántas capas del modelo van a la GPU (VRAM) y cuántas quedan en CPU (RAM).       | Qué parte del trabajo se hace en la cocina rápida (GPU) y qué parte en la lenta (CPU). Todo en GPU da la máxima velocidad. |
| **num_thread**                         | Hilos de CPU usados.                                                                | Cuántos ayudantes de cocina trabajan. Lo ideal es igualarlo a tus núcleos físicos.                                          |
| **Batch size**                         | Cuántos tokens del prompt se procesan juntos.                                      | Picar 512 cebollas de una vez en vez de una por una.                                                                           |
| **Flash Attention**                    | Algoritmo que ahorra memoria y acelera, sobre todo con contextos largos.            | Una técnica de cocina más eficiente. Conviene activarla.                                                                     |
| **KV cache quantization (q8_0, q4_0)** | Comprime la memoria del contexto.                                                   | Tomar apuntes abreviados para que quepan más en el mesón.                                                                    |
| **keep_alive**                         | Cuánto tiempo el modelo queda cargado en memoria después de usarlo.               | Cuánto rato el chef espera antes de irse a casa.                                                                              |
| **mmap / mlock**                       | Cómo se carga el archivo en memoria (mapeado o bloqueado en RAM).                  | Detalles de logística; casi nunca hay que tocarlos.                                                                           |

> ⚠️ **Trampa común:** subir el context length a 32k o 128k **consume mucha memoria extra** por el KV cache. Si el modelo de pronto se vuelve lento, probablemente se "derramó" de la GPU a la RAM.

---

## 4. Dónde se configura cada cosa

### 4.1 Ollama (puerto `11434`)

#### a) En caliente, dentro de `ollama run`

```
/set parameter temperature 0.2
/set parameter num_ctx 8192
/set system "Eres un experto en SQL"
```

#### b) Permanente, con un `Modelfile` (la "receta" del modelo)

```dockerfile
FROM qwen2.5-coder:7b
PARAMETER temperature 0.2
PARAMETER num_ctx 8192
PARAMETER top_p 0.9
PARAMETER repeat_penalty 1.1
SYSTEM """Eres un ingeniero de datos experto en SQL y Python.
Responde en español y explica brevemente cada consulta."""
```

Crear y ejecutar el modelo personalizado:

```powershell
ollama create sql-asistente -f Modelfile
ollama run sql-asistente
```

#### c) Variables de entorno del servidor

En Windows: *Configuración → Variables de entorno*, o `setx` en PowerShell. **Después reinicia Ollama.**

```powershell
setx OLLAMA_CONTEXT_LENGTH 8192
setx OLLAMA_FLASH_ATTENTION 1
setx OLLAMA_KV_CACHE_TYPE q8_0
setx OLLAMA_KEEP_ALIVE 30m
setx OLLAMA_NUM_PARALLEL 2
setx OLLAMA_HOST 0.0.0.0:11434
```

| Variable                   | Para qué sirve                                          |
| -------------------------- | -------------------------------------------------------- |
| `OLLAMA_CONTEXT_LENGTH`  | Contexto por defecto para todos los modelos              |
| `OLLAMA_FLASH_ATTENTION` | Activa Flash Attention                                   |
| `OLLAMA_KV_CACHE_TYPE`   | Cuantización del KV cache (`f16`, `q8_0`, `q4_0`) |
| `OLLAMA_KEEP_ALIVE`      | Tiempo que el modelo queda cargado                       |
| `OLLAMA_NUM_PARALLEL`    | Peticiones simultáneas por modelo                       |
| `OLLAMA_HOST`            | IP y puerto donde escucha el servidor                    |

#### d) Por cada llamada a la API

Con el campo `"options"` del JSON:

```json
{
  "model": "qwen2.5-coder:7b",
  "prompt": "Escribe un SELECT de ventas por mes",
  "options": {
    "temperature": 0.2,
    "num_ctx": 8192
  }
}
```

#### Comandos útiles

| Comando                  | Qué muestra                                |
| ------------------------ | ------------------------------------------- |
| `ollama ps`            | Modelos cargados y % en GPU/CPU             |
| `ollama show <modelo>` | Parámetros, template y detalles del modelo |
| `ollama list`          | Modelos descargados                         |

### 4.2 LM Studio (puerto `1234`, compatible con la API de OpenAI)

| Dónde                           | Qué se configura                                                                                                                                          |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Al cargar el modelo**    | Context Length, GPU Offload (slider de capas), CPU Threads, Evaluation Batch Size, Flash Attention, K/V Cache Quantization, Keep Model in Memory, Try mmap |
| **Panel derecho del chat** | System Prompt, Temperature, Top K, Top P, Min P, Repeat Penalty, Max Tokens, Stop Strings, Seed                                                            |
| **Pestaña Developer**     | Servidor local para conectarlo con tus scripts, KNIME, n8n, etc.                                                                                           |

La gran ventaja de LM Studio es que **te muestra visualmente si el modelo cabe en tu GPU** antes de cargarlo.

---

## 5. Paso a paso para elegir y configurar un modelo

1. **Mira tu VRAM** (en Windows: Administrador de tareas → Rendimiento → GPU).
2. **Elige el tamaño:** busca un modelo en Q4_K_M que ocupe ~70 % de tu VRAM. El resto queda para el contexto.
3. **Define el contexto:** parte con 8k y sube solo si lo necesitas (documentos largos, RAG).
4. **Activa Flash Attention** y, si te falta memoria, usa KV cache en q8_0.
5. **Ajusta la temperatura según el uso:** baja para SQL/código y media para chat.
6. **Escribe un system prompt** con tu rol, el idioma y el formato de respuesta.
7. **Verifica:** con `ollama ps` (o el indicador de LM Studio) confirma que está "100 % GPU".

---

## 6. Resumen

| Grupo                 | Define                                           | Ejemplos                                               |
| --------------------- | ------------------------------------------------ | ------------------------------------------------------ |
| **Modelo**      | *Qué tan bueno y pesado es*                   | Parámetros, cuantización, formato                    |
| **Generación** | *Cómo elige las palabras*                     | temperature, top_p, top_k, repeat_penalty              |
| **Hardware**    | *Cuánta memoria usa y qué tan rápido corre* | Context length, GPU offload, KV cache, Flash Attention |
