# =============================================================================
# EJERCICIO – Nivel 6: datos reales (SQLite)
#
# Objetivo:  las herramientas dejan de leer diccionarios de ejemplo y
#            consultan una base de datos SQLite (tienda.db) con SQL.
#            Además hay una herramienta nueva: buscar_cliente_por_nombre.
#            El bucle del agente es el mismo del nivel 5 (ya resuelto).
# Enunciado: How-To-Guia-Agente-LLM-Local.md → Parte 3 → Nivel 6 → Ejercicio del nivel 6
#
# Completa los TODO [1] a [6] y después:
#   Comprueba:  pytest tests/test_nivel_06.py -v
#   Ejecuta:    python ejercicios/06_datos_reales.py
#   Compara:    solucion/06_datos_reales.py
#
# Regla de oro de este nivel: los valores NUNCA van dentro del texto del SQL
# (nada de f-strings con el SQL). Se escribe "?" y el valor va aparte.
# =============================================================================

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
        # TODO [1] Crea las tablas y carga los datos iniciales:
        #   1. conexion.executescript(ESQUEMA_SQL)   → ejecuta los dos CREATE TABLE
        #   2. conexion.executemany(<INSERT>, CLIENTES_INICIALES)
        #      El INSERT lleva un "?" por columna:
        #        "INSERT INTO clientes VALUES (?, ?, ?)"
        #   3. Lo mismo con PEDIDOS_INICIALES (la tabla pedidos tiene 4 columnas).
        #   4. conexion.commit()   → sin esto, los cambios no se guardan
        raise NotImplementedError("Completa el TODO [1]")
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
        # TODO [2] Ejecuta la consulta con sus parámetros y devuelve TODAS las filas.
        #   Pista: conexion.execute(sql, parametros) y después .fetchall()
        #   (devuelve una lista de tuplas, una por fila).
        raise NotImplementedError("Completa el TODO [2]")
    finally:
        conexion.close()


# ---------------------------------------------------------------------------
# Contratos de entrada de cada herramienta
# ---------------------------------------------------------------------------

IdCliente = Annotated[StrictInt, Field(gt=0, description="Número del cliente")]


class BuscarClienteInput(BaseModel):
    model_config = {"extra": "forbid"}
    id_cliente: IdCliente


# TODO [3] Contrato de la herramienta nueva: buscar por nombre o parte del nombre.
#   - Rechaza campos extra (model_config = {"extra": "forbid"}).
#   - Un campo nombre: str con Field(...):
#       min_length=2, max_length=50  → ni una sola letra ni un texto enorme
#       description="Nombre o parte del nombre del cliente, por ejemplo 'Ana' o 'García'"
#     La descripción llega al modelo dentro de TOOLS: le explica qué poner.
class BuscarClientePorNombreInput(BaseModel):
    pass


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
    # TODO [4] Busca los clientes cuyo nombre CONTIENE entrada.nombre.
    #   1. Usa consultar() con este SQL (fíjate en el "?"):
    #        "SELECT id_cliente, nombre FROM clientes WHERE nombre LIKE ? ORDER BY id_cliente"
    #      y como parámetro una tupla con el patrón f"%{entrada.nombre}%"
    #      (% = "cualquier texto": busca el nombre en cualquier parte).
    #      Ojo: la f-string es para el VALOR del parámetro, no para el SQL.
    #   2. Si no hay filas, devuelve "No hay clientes con ese nombre".
    #   3. Si hay, una línea por cliente:  "Cliente 2: Ana García"  (unidas con "\n").
    raise NotImplementedError("Completa el TODO [4]")


def buscar_pedidos(entrada: BuscarPedidosInput):
    if not consultar("SELECT 1 FROM clientes WHERE id_cliente = ?", (entrada.id_cliente,)):
        return "Cliente no encontrado"

    sql = "SELECT id_pedido, producto, estado FROM pedidos WHERE id_cliente = ?"
    parametros = [entrada.id_cliente]

    # TODO [5] Filtro opcional por estado: SOLO si entrada.estado no es None,
    #   añade " AND estado = ?" al final de sql y el estado a parametros.
    #   Así hay siempre tantos "?" como parámetros.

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
    # TODO [6] Registra la herramienta nueva "buscar_cliente_por_nombre":
    #   (función, contrato, descripción). La descripción es lo que el modelo
    #   lee para decidir cuándo usarla; por ejemplo:
    #   "Busca clientes por su nombre y devuelve su número. Úsala cuando la "
    #   "pregunta da un nombre en lugar de un número de cliente."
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
# (python ejercicios/06_datos_reales.py). Si otro programa lo importa, como los
# tests del nivel 7, no se ejecuta: así puede usar sus funciones sin que se
# quede esperando una pregunta.
if __name__ == "__main__":
    main()
