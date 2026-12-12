# =============================================================================
# EJERCICIO – Nivel 1: agente básico (LLM + contrato + herramienta)
#
# Objetivo:  el LLM extrae el número de cliente de una pregunta, un contrato
#            (Pydantic) lo valida y una herramienta busca al cliente.
# Enunciado: How-To-Guia-Agente-LLM-Local.md → Parte 3 → Nivel 1 → Ejercicio del nivel 1
#
# Completa los TODO [1] a [4] y después:
#   Comprueba:  pytest tests/test_nivel_01.py -v
#   Ejecuta:    python ejercicios/01_agente_basico.py
#   Compara:    solucion/01_agente_basico.py
# =============================================================================

from openai import OpenAI
from pydantic import BaseModel, ValidationError


# Identificador del modelo en LM Studio (ver http://localhost:1234/v1/models)
MODELO = "qwen2.5-7b-instruct-1m"

# Conexión al servidor local de LM Studio (ya resuelto en el nivel 0)
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)


# TODO [1] Contrato: define lo que acepta la herramienta.
#   Un único campo, id_cliente, de tipo int.
#   Pista: los campos se declaran como atributos con su tipo:  nombre: tipo
class BuscarClienteInput(BaseModel):
    pass


# TODO [2] Herramienta: busca el cliente en el diccionario.
#   - Recibe un BuscarClienteInput (input_data), no un número suelto.
#   - Devuelve el nombre del cliente o "Cliente no encontrado" si no existe.
#   Pista: dict.get(clave, valor_por_defecto)
def buscar_cliente(input_data):

    clientes = {
        1: "Juan Pérez",
        2: "Ana García",
        3: "Pedro López"
    }

    raise NotImplementedError("Completa el TODO [2]")


# TODO [3] LLM: pide al modelo que extraiga el número de cliente.
#   - Usa model=MODELO y temperature=0 (así responde siempre igual).
#   - El mensaje de sistema ya está escrito.
#   - Añade DOS ejemplos few-shot entre el sistema y la pregunta: cada uno es un
#     par {"role": "user", ...} + {"role": "assistant", ...} con la respuesta
#     esperada (solo el número). Por ejemplo: "¿Quién es el cliente 7?" → "7".
#   - Devuelve el texto de la respuesta sin espacios ni saltos de línea (.strip()).
def extraer_id(pregunta):

    mensaje_sistema = {
        "role": "system",
        "content":
        '''
        Extrae únicamente el número
        del cliente.

        Responde sólo el número.
        '''
    }

    raise NotImplementedError("Completa el TODO [3]")


def main():
    pregunta = input("Pregunta: ")

    texto = extraer_id(pregunta)

    # TODO [4] Une las piezas:
    #   1. Convierte `texto` a int y crea un BuscarClienteInput con él.
    #   2. Si falla (ValueError al convertir o ValidationError del contrato),
    #      muestra: "El modelo no devolvió un número de cliente válido."
    #      y la respuesta del modelo.
    #   3. Si no falla, llama a buscar_cliente(...) y muestra el resultado.
    #   Pista: try / except (ValueError, ValidationError) / else
    raise NotImplementedError("Completa el TODO [4]")


if __name__ == "__main__":
    main()
