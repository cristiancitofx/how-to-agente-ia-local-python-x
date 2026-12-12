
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
