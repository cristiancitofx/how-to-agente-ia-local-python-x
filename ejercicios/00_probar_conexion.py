# =============================================================================
# EJERCICIO – Nivel 0: probar la conexión con LM Studio
#
# Objetivo:  enviar una pregunta al modelo local y mostrar su respuesta.
# Enunciado: How-To-Guia-Agente-LLM-Local.md → Parte 1 → Paso 5 → Ejercicio del nivel 0
#
# Completa los TODO [1] a [3] y después:
#   Comprueba:  pytest tests/test_nivel_00.py -v
#   Ejecuta:    python ejercicios/00_probar_conexion.py
#   Compara:    solucion/00_probar_conexion.py
# =============================================================================

from openai import OpenAI


# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"


# TODO [1] Crea el cliente que se conecta al servidor local de LM Studio.
#   - base_url: la dirección del servidor, "http://localhost:1234/v1"
#   - api_key:  LM Studio no la revisa, pero la librería exige una; usa "lm-studio"
#   Pista: client = OpenAI(base_url=..., api_key=...)
client = None


def preguntar(texto):
    # TODO [2] Envía `texto` al modelo con client.chat.completions.create(...)
    #   - model:    MODELO
    #   - messages: una lista con un solo mensaje {"role": "user", "content": texto}
    #   Guarda el resultado en la variable `response`.

    # TODO [3] Devuelve el texto de la respuesta.
    #   Pista: la respuesta está en response.choices[0].message.content

    raise NotImplementedError("Completa los TODO [2] y [3]")


if __name__ == "__main__":
    print(preguntar("Capital de España ?"))
