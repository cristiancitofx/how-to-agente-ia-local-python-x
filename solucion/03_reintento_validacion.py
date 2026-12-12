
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
