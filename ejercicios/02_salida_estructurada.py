# =============================================================================
# EJERCICIO – Nivel 2: salida estructurada
#
# Objetivo:  en lugar de "responde solo el número", el servidor obliga al
#            modelo a responder con un JSON que cumple un contrato.
# Enunciado: How-To-Guia-Agente-LLM-Local.md → Parte 3 → Nivel 2 → Ejercicio del nivel 2
#
# Completa los TODO [1] a [3] y después:
#   Comprueba:  pytest tests/test_nivel_02.py -v
#   Ejecuta:    python ejercicios/02_salida_estructurada.py
#   Compara:    solucion/02_salida_estructurada.py
# =============================================================================

from typing import Optional

from openai import OpenAI
from pydantic import BaseModel, ValidationError


# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"

# Conexión al servidor local de LM Studio (ya resuelto en el nivel 0)
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)


# TODO [1] Contrato 1: lo que el LLM debe devolver.
#   Un campo id_cliente que puede ser un int o None (null en JSON): así el
#   modelo no está obligado a inventar un número si la pregunta no trae ninguno.
#   Pista: Optional[int]. No le pongas valor por defecto: el campo debe
#   aparecer siempre en el JSON, aunque valga null.
class ExtraccionCliente(BaseModel):
    pass


# Contrato 2 y herramienta: ya resueltos en el nivel 1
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
        # TODO [2] Pide la salida estructurada con el argumento response_format.
        #   Es un diccionario con:
        #     - "type": "json_schema"
        #     - "json_schema": otro diccionario con
        #         "name":   "ExtraccionCliente"
        #         "strict": True
        #         "schema": el esquema JSON del contrato (método model_json_schema())
        #   Escríbelo aquí:  response_format={ ... }
    )

    return respuesta.choices[0].message.content


def main():
    pregunta = input("Pregunta: ")

    texto = extraer(pregunta)
    print("JSON del modelo:", texto)

    # TODO [3] Valida el JSON y decide:
    #   1. Convierte `texto` en un ExtraccionCliente.
    #      Pista: ExtraccionCliente.model_validate_json(texto)
    #   2. Si no cumple el contrato (ValidationError), muestra
    #      "La respuesta del modelo no cumple el contrato:" y el error.
    #   3. Si id_cliente es None, muestra
    #      "La pregunta no menciona ningún número de cliente."
    #   4. Si no, crea el BuscarClienteInput, llama a buscar_cliente(...)
    #      y muestra el resultado.
    raise NotImplementedError("Completa el TODO [3]")


if __name__ == "__main__":
    main()
