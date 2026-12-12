from openai import OpenAI


# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"

# Conexión al servidor local de LM Studio (Model Server, puerto 1234)
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)


def preguntar(texto):
    # Envía un mensaje al modelo y devuelve el texto de su respuesta
    response = client.chat.completions.create(
        model=MODELO,
        messages=[
            {
                "role": "user",
                "content": texto
            }
        ]
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    print(preguntar("Capital de España ?"))
