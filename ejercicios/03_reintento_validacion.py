# =============================================================================
# EJERCICIO – Nivel 3: reintento con el error de validación
#
# Objetivo:  si la respuesta del modelo no cumple el contrato, no rendirse:
#            devolverle el error de validación y pedirle que lo corrija
#            (autocorrección), hasta MAX_INTENTOS veces.
# Enunciado: How-To-Guia-Agente-LLM-Local.md → Parte 3 → Nivel 3 → Ejercicio del nivel 3
#
# Completa los TODO [1] a [3] y después:
#   Comprueba:  pytest tests/test_nivel_03.py -v
#   Ejecuta:    python ejercicios/03_reintento_validacion.py
#   Compara:    solucion/03_reintento_validacion.py
# =============================================================================

from typing import Optional

from openai import OpenAI
from pydantic import BaseModel, Field, StrictInt, ValidationError


# Conexión al servidor local de LM Studio (ya resuelto en el nivel 0)
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)

# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"

# Número máximo de veces que se pide al modelo una respuesta válida
MAX_INTENTOS = 3


# TODO [1] Contrato 1, ahora más estricto. Lo que el LLM debe devolver:
#   - model_config = {"extra": "forbid"}  → rechaza campos que no estén en el contrato
#   - id_cliente: Optional[StrictInt]     → entero de verdad (no "2" como texto) o None
#   - = Field(gt=0)                       → regla de negocio: mayor que 0
#   Ojo: Field(gt=0) no da valor por defecto, así que el campo sigue siendo
#   obligatorio (debe aparecer en el JSON, aunque valga null).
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


# En este nivel no se usa response_format: el modelo responde texto libre
# y puede equivocarse. Justo eso es lo que el reintento va a corregir.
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
    # TODO [2] Convierte el ValidationError en un texto corto para el modelo.
    #   Una línea por error, con el formato:   - <campo>: <mensaje>
    #   Pistas:
    #     - error.errors(include_url=False) da una lista de diccionarios
    #       (sin las URLs de la documentación de Pydantic).
    #     - e["loc"] es una tupla con la ruta del campo, p. ej. ("id_cliente",).
    #       Únela con "." (convierte cada parte con str). Si está vacía, usa "respuesta".
    #     - e["msg"] es el mensaje del error.
    #     - Junta las líneas con "\n".
    #   Ejemplo de resultado:
    #     - id_cliente: Input should be a valid integer
    raise NotImplementedError("Completa el TODO [2]")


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

        # TODO [3] Valida y, si falla, prepara el siguiente intento:
        #   try:
        #     - Valida `texto` con ExtraccionCliente.model_validate_json(...)
        #       y devuelve (return) el resultado: así termina el bucle.
        #   except ValidationError as error:
        #     1. errores = describir_errores(error), y muéstralo con print.
        #     2. Añade a `messages` la respuesta incorrecta del modelo:
        #          {"role": "assistant", "content": texto}
        #     3. Añade a `messages` un mensaje del usuario (rol "user") que diga
        #        que la respuesta no cumple el contrato, incluya `errores`
        #        y pida de nuevo ÚNICAMENTE el JSON.
        #   Así, en la vuelta siguiente el modelo ve qué hizo mal.
        raise NotImplementedError("Completa el TODO [3]")

    # Se agotaron los intentos
    return None


def main():
    pregunta = input("Pregunta: ")

    extraccion = extraer_cliente(pregunta)

    print()

    if extraccion is None:
        print(f"El modelo no dio una respuesta válida en {MAX_INTENTOS} intentos.")

    elif extraccion.id_cliente is None:
        print("La pregunta no menciona ningún número de cliente.")

    else:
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
