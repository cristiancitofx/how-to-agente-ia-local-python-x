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
