# =============================================================================
# EJERCICIO – Nivel 4: varias herramientas
#
# Objetivo:  el modelo ya no solo extrae un número: elige QUÉ herramienta
#            usar entre varias. Cada opción tiene su contrato, y Pydantic
#            elige el contrato correcto mirando el campo "herramienta"
#            (unión discriminada). Un registro une cada nombre con su función.
# Enunciado: How-To-Guia-Agente-LLM-Local.md → Parte 3 → Nivel 4 → Ejercicio del nivel 4
#
# Completa los TODO [1] a [4] y después:
#   Comprueba:  pytest tests/test_nivel_04.py -v
#   Ejecuta:    python ejercicios/04_varias_herramientas.py
#   Compara:    solucion/04_varias_herramientas.py
# =============================================================================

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


# TODO [1] Completa las otras tres opciones, siguiendo el ejemplo de UsarBuscarCliente:
#   - UsarBuscarPedidos: hereda de BuscarPedidosInput,
#     herramienta: Literal["buscar_pedidos"]
#   - UsarSaldoCliente: hereda de SaldoClienteInput,
#     herramienta: Literal["saldo_cliente"]
#   - SinHerramienta: para preguntas que ninguna herramienta puede responder.
#     Hereda de BaseModel (no tiene datos de entrada), rechaza campos extra
#     (model_config = {"extra": "forbid"}) y herramienta: Literal["ninguna"]

class UsarBuscarPedidos(BuscarPedidosInput):
    pass


class UsarSaldoCliente(SaldoClienteInput):
    pass


class SinHerramienta(BaseModel):
    pass


# TODO [2] La decisión del modelo es UNA de las cuatro opciones.
#   1. Decision: la unión discriminada de las cuatro clases. Pista:
#        Annotated[Union[<las 4 clases>], Field(discriminator="herramienta")]
#      Pydantic mira el campo "herramienta" y valida el resto del JSON
#      solo con el contrato de esa opción.
#   2. validador_decision: un TypeAdapter(Decision). Una unión no es una
#      clase BaseModel, así que no tiene model_validate_json: el TypeAdapter
#      le da el método validate_json(texto).
Decision = None

validador_decision = None


# Registro: nombre de la herramienta -> (función, contrato de entrada)
# TODO [3] Completa el registro con las otras dos herramientas.
#   Clave: el nombre (el mismo que el Literal de su opción).
#   Valor: una tupla (función, contrato de entrada). Ojo: la función, sin ().
#   "ninguna" no va en el registro: no ejecuta nada.
HERRAMIENTAS = {
    "buscar_cliente": (buscar_cliente, BuscarClienteInput),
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
        # TODO [4] Ejecuta la herramienta elegida usando el registro:
        #   1. Saca la función y el contrato de HERRAMIENTAS con el nombre
        #      decision.herramienta (sin if/elif por cada herramienta).
        #   2. Construye la entrada con SU contrato: todos los campos de la
        #      decisión menos "herramienta". Pista:
        #        contrato(**decision.model_dump(exclude={"herramienta"}))
        #   3. Muestra:
        #        print(f"Herramienta: {decision.herramienta}")
        #        print(f"Entrada:     {entrada.model_dump()}")
        #        print("Resultado:")
        #      y después el resultado de llamar a la función con la entrada.
        raise NotImplementedError("Completa el TODO [4]")


if __name__ == "__main__":
    main()
