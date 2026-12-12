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
