# =============================================================================
# EJERCICIO – Nivel 5: tool calling (el primer agente de verdad)
#
# Objetivo:  ya no le pedimos al modelo un JSON "a mano". Le enviamos la
#            lista de herramientas (tools=) y él decide si llamar a una,
#            a varias o a ninguna. El programa ejecuta lo que pide, le
#            devuelve los resultados y repite (bucle del agente) hasta que
#            el modelo da la respuesta final o se llega a MAX_VUELTAS.
# Enunciado: How-To-Guia-Agente-LLM-Local.md → Parte 3 → Nivel 5 → Ejercicio del nivel 5
#
# Completa los TODO [1] a [5] y después:
#   Comprueba:  pytest tests/test_nivel_05.py -v
#   Ejecuta:    python ejercicios/05_tool_calling.py
#   Compara:    solucion/05_tool_calling.py
# =============================================================================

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

# TODO [1] Crea TOOLS a partir de HERRAMIENTAS: un elemento por herramienta,
#   con esta forma (es el formato que espera el argumento tools=):
#     {
#         "type": "function",
#         "function": {
#             "name":        <nombre de la herramienta>,
#             "description": <su descripción>,
#             "parameters":  <esquema JSON de su contrato: model_json_schema()>,
#         },
#     }
#   Pista: recorre HERRAMIENTAS.items(); cada valor es la tupla
#   (funcion, contrato, descripcion). Puedes usar un bucle o una
#   comprensión de lista [ ... for nombre, (funcion, contrato, descripcion) in ... ]
TOOLS = []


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

    # TODO [2] Valida los argumentos con el contrato y ejecuta la herramienta:
    #   1. entrada = contrato.model_validate_json(argumentos)
    #   2. Si lanza ValidationError, NO dejes que el programa se caiga:
    #      devuelve un texto que empiece por "Error: argumentos no válidos"
    #      e incluya los errores, por ejemplo:
    #        Error: argumentos no válidos (id_cliente: Input should be greater than 0).
    #      Pista: error.errors(include_url=False), como en el nivel 3.
    #      El modelo leerá ese texto como resultado y podrá corregirse.
    #   3. Si es válido, devuelve funcion(entrada).
    raise NotImplementedError("Completa el TODO [2]")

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
                # TODO [3a] Envía las herramientas disponibles: tools=TOOLS
            )
        except APIError as error:
            # Por ejemplo, si el modelo genera una petición de herramienta
            # mal formada, LM Studio no puede interpretarla y devuelve un error
            # error.body contiene el motivo que envía LM Studio
            return f"Error del servidor: {error.body or error.message}"

        mensaje = respuesta.choices[0].message

        # TODO [3b] Caso 1: el modelo NO pide herramientas -> es la respuesta final.
        #   Si mensaje.tool_calls está vacío (None o []), devuelve mensaje.content.
        #   Así termina el bucle del agente.
        raise NotImplementedError("Completa el TODO [3]")

        # Caso 2: el modelo pide una o varias herramientas.
        # TODO [4] Guarda en el historial el mensaje del modelo con sus peticiones:
        #   messages.append({
        #       "role": "assistant",
        #       "content": mensaje.content,
        #       "tool_calls": [ un diccionario por cada llamada de mensaje.tool_calls ],
        #   })
        #   Cada diccionario de "tool_calls":
        #       {"id": llamada.id, "type": "function",
        #        "function": {"name": llamada.function.name,
        #                     "arguments": llamada.function.arguments}}
        #   Sin este mensaje, los resultados (rol "tool") no responden a nada
        #   y el servidor no sabría a qué petición corresponde cada uno.

        # Después se ejecuta cada herramienta y se añade su resultado con
        # el rol "tool". tool_call_id indica a qué petición responde.
        for llamada in mensaje.tool_calls:
            resultado = ejecutar_herramienta(llamada)

            print(f"[Vuelta {vuelta}] El modelo pide: "
                  f"{llamada.function.name}({llamada.function.arguments})")
            print("           Resultado: " + resultado.replace("\n", "\n                      "))

            # TODO [5] Añade el resultado al historial con el rol "tool":
            #   {"role": "tool", "tool_call_id": <el id de la llamada>, "content": resultado}
            #   tool_call_id indica a qué petición responde este resultado.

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
